import asyncio
import logging
import time
from abc import ABC, abstractmethod
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

from app.db.enums import IntegrationMode
from app.parsers.schemas import NormalizedListing

logger = logging.getLogger(__name__)


class ParserComplianceError(RuntimeError):
    """Raised when a parser action violates robots.txt, ToS, or integration mode."""


class BaseParser(ABC):
    source_code: str
    base_url: str
    user_agent: str = "SerbianPropertyHubBot/1.0 (+https://serbianpropertyhub.example/bot)"

    def __init__(
        self,
        integration_mode: IntegrationMode = IntegrationMode.DISABLED,
        rate_limit_rpm: int = 20,
        max_retries: int = 3,
        partner_feed_url: str | None = None,
        partner_api_key: str | None = None,
        scrape_urls: list[str] | None = None,
    ) -> None:
        self.integration_mode = integration_mode
        self.rate_limit_rpm = max(1, rate_limit_rpm)
        self.max_retries = max(1, max_retries)
        self.partner_feed_url = partner_feed_url
        self.partner_api_key = partner_api_key
        self._last_request_ts: float = 0.0
        self._robots_cache: dict[str, RobotFileParser] = {}

    async def _respect_rate_limit(self) -> None:
        min_interval = 60.0 / self.rate_limit_rpm
        elapsed = time.monotonic() - self._last_request_ts
        if elapsed < min_interval:
            await asyncio.sleep(min_interval - elapsed)
        self._last_request_ts = time.monotonic()

    def is_url_allowed_by_robots(self, url: str, robots_txt_content: str | None = None) -> bool:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        rp = self._robots_cache.get(origin)
        if rp is None:
            rp = RobotFileParser()
            if robots_txt_content is not None:
                rp.parse(robots_txt_content.splitlines())
            else:
                rp.set_url(f"{origin}/robots.txt")
                try:
                    with httpx.Client(
                        timeout=10.0, headers={"User-Agent": self.user_agent}
                    ) as client:
                        resp = client.get(f"{origin}/robots.txt")
                        if resp.status_code == 200:
                            rp.parse(resp.text.splitlines())
                        elif resp.status_code in (401, 403):
                            return False
                        else:
                            rp.parse(["User-agent: *", "Disallow:"])
                except httpx.HTTPError:
                    return False
            self._robots_cache[origin] = rp
        return rp.can_fetch(self.user_agent, url)

    async def fetch_with_retry(
        self, url: str, headers: dict[str, str] | None = None
    ) -> httpx.Response:
        if self.integration_mode == IntegrationMode.DISABLED:
            raise ParserComplianceError(f"Source '{self.source_code}' is disabled.")

        if self.integration_mode == IntegrationMode.AUTHORIZED_SCRAPE:
            if not self.is_url_allowed_by_robots(url):
                raise ParserComplianceError(f"Blocked by robots.txt: {url}")

        merged_headers = {"User-Agent": self.user_agent, **(headers or {})}
        last_exc: Exception | None = None

        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
            for attempt in range(1, self.max_retries + 1):
                await self._respect_rate_limit()
                try:
                    response = await client.get(url, headers=merged_headers)
                    if self.integration_mode == IntegrationMode.AUTHORIZED_SCRAPE:
                        final_url = str(response.url)
                        initial_host = (urlparse(url).hostname or "").lower()
                        final_host = (response.url.host or "").lower()
                        if initial_host.startswith("www."):
                            initial_host = initial_host[4:]
                        if final_host.startswith("www."):
                            final_host = final_host[4:]
                        if initial_host != final_host:
                            raise ParserComplianceError(
                                f"Cross-domain redirect refused: {url} -> {final_url}"
                            )
                        if not self.is_url_allowed_by_robots(final_url):
                            raise ParserComplianceError(
                                f"Redirect target blocked by robots.txt: {final_url}"
                            )
                    if response.status_code in (403, 429):
                        logger.warning(
                            "Source %s returned %s on %s (attempt %s/%s)",
                            self.source_code,
                            response.status_code,
                            url,
                            attempt,
                            self.max_retries,
                        )
                        if response.status_code == 403:
                            raise ParserComplianceError(
                                f"Access forbidden (HTTP 403) at {url}; will not bypass."
                            )
                    response.raise_for_status()
                    return response
                except ParserComplianceError:
                    raise
                except httpx.HTTPError as exc:
                    last_exc = exc
                    if attempt < self.max_retries:
                        await asyncio.sleep(2**attempt)

        raise RuntimeError(f"Failed to fetch {url} after {self.max_retries} attempts: {last_exc}")

    @abstractmethod
    async def check_availability(self) -> bool:
        """Verify that the source or partner feed is reachable and permitted."""

    @abstractmethod
    async def fetch_listings(self) -> list[NormalizedListing]:
        """Fetch and normalize listings from the authorized channel."""
