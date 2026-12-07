import re
from typing import Any

from app.db.enums import IntegrationMode
from app.parsers.base import ParserComplianceError
from app.parsers.html_source import HTMLSourceParser
from app.parsers.schemas import NormalizedListing
from app.parsers.utils import (
    normalize_currency,
    normalize_deal_type,
    normalize_property_type,
    parse_decimal,
    parse_iso_datetime,
    resolve_city_slug,
)


class NekretnineAdapter(HTMLSourceParser):
    """Adapter for nekretnine.rs supporting partner feed / authorized channels."""

    source_code = "nekretnine"
    base_url = "https://www.nekretnine.rs"
    listing_patterns = (
        r"www\.nekretnine\.rs/(?!search-list|terms|news|user/)[^?#]+/\d{4,}(?:/|$)",
    )
    default_scrape_urls = ("https://www.nekretnine.rs/stambeni-objekti/stanovi/izdavanje-prodaja/",)

    async def check_availability(self) -> bool:
        if self.integration_mode == IntegrationMode.DISABLED:
            return False
        if self.integration_mode == IntegrationMode.AUTHORIZED_SCRAPE:
            return bool(self.scrape_urls) and all(
                self.is_url_allowed_by_robots(url) for url in self.scrape_urls
            )
        if self.integration_mode == IntegrationMode.PARTNER_FEED and self.partner_feed_url:
            resp = await self.fetch_with_retry(self.partner_feed_url)
            return resp.status_code == 200
        return self.is_url_allowed_by_robots(self.base_url)

    def normalize_record(self, raw: dict[str, Any]) -> NormalizedListing:
        city_name = str(raw.get("city", "")).strip()
        return NormalizedListing(
            source_code=self.source_code,
            external_id=str(raw["id"]),
            external_url=str(raw["url"]),
            title_sr=str(raw["title"]).strip(),
            description_sr=raw.get("description"),
            deal_type=normalize_deal_type(raw.get("deal_type")),
            property_type=normalize_property_type(raw.get("property_type")),
            price=parse_decimal(raw.get("price")),
            currency=normalize_currency(raw.get("currency")),
            city_slug=resolve_city_slug(city_name),
            city_name_sr=city_name or None,
            district_name_sr=raw.get("district"),
            address=raw.get("address"),
            area_sqm=parse_decimal(raw.get("area_sqm")),
            rooms=parse_decimal(raw.get("rooms")),
            floor=raw.get("floor"),
            total_floors=raw.get("total_floors"),
            year_built=raw.get("year_built"),
            heating=raw.get("heating"),
            parking=raw.get("parking"),
            terrace_balcony=raw.get("terrace_balcony"),
            furnished=raw.get("furnished"),
            media_urls=list(raw.get("images") or []),
            storage_allowed=False,
            latitude=raw.get("latitude"),
            longitude=raw.get("longitude"),
            published_at=parse_iso_datetime(raw.get("published_at")),
            contact_info=None,
            raw_payload=raw,
        )

    def extract_external_id(self, url: str) -> str | None:
        match = re.search(r"/(\d{4,})(?:/|$)", url)
        return match.group(1) if match else None

    async def fetch_listings(self) -> list[NormalizedListing]:
        if self.integration_mode == IntegrationMode.AUTHORIZED_SCRAPE:
            return await self.fetch_html_listings()
        if self.integration_mode != IntegrationMode.PARTNER_FEED or not self.partner_feed_url:
            raise ParserComplianceError("nekretnine.rs requires an authorized partner feed URL.")
        resp = await self.fetch_with_retry(self.partner_feed_url)
        payload = resp.json()
        records = payload if isinstance(payload, list) else payload.get("items", [])
        return [self.normalize_record(r) for r in records if "id" in r and "url" in r]
