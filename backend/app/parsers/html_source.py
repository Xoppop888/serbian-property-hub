"""Small, conservative HTML listing extractor used only in authorized scrape mode.

It reads the public HTML already returned by a source, extracts visible card text
and source listing links, and never executes page JavaScript or calls hidden APIs.
"""

from __future__ import annotations

import logging
import re
from decimal import Decimal
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from app.db.enums import CurrencyCode, DealType, IntegrationMode, PropertyType
from app.parsers.base import BaseParser, ParserComplianceError
from app.parsers.schemas import NormalizedListing
from app.parsers.utils import normalize_currency, parse_decimal

logger = logging.getLogger(__name__)

ROOMS = {
    "garsonjera": "0.5",
    "jednosoban": "1",
    "jednoiposoban": "1.5",
    "dvosoban": "2",
    "dvoiposoban": "2.5",
    "trosoban": "3",
    "troiposoban": "3.5",
    "cetvorosoban": "4",
    "četvorosoban": "4",
    "cetvoroiposoban": "4.5",
    "četvoroiposoban": "4.5",
    "petosoban": "5",
    "šestosoban": "6",
}
CITY_NAMES = (
    "novi sad",
    "novi pazar",
    "kragujevac",
    "zrenjanin",
    "subotica",
    "pančevo",
    "pancevo",
    "čačak",
    "cacak",
    "kraljevo",
    "užice",
    "uzice",
    "beograd",
    "belgrade",
    "niš",
    "nis",
)


def _text(node: Tag) -> str:
    return " ".join(node.stripped_strings).strip()


def _num(text: str | None) -> Decimal | None:
    if not text:
        return None
    return parse_decimal(text)


def _find_city(text: str, url: str) -> str | None:
    combined = f"{text} {url}".lower().replace("-", " ")
    for name in CITY_NAMES:
        if name in combined:
            return name
    return None


def _card_for(anchor: Tag, source: str) -> Tag:
    if source == "cityexpert":
        card = anchor.find_parent(class_=re.compile(r"property-card"))
        if isinstance(card, Tag):
            return card
    node = anchor
    for _ in range(8):
        parent = node.parent
        if not isinstance(parent, Tag):
            break
        classes = " ".join(parent.get("class", []))
        if any(
            token in classes.lower()
            for token in ("listing-card", "property-card", "offer-card", "rounded-xl")
        ):
            return parent
        node = parent
    # Conservative fallback: card-sized ancestor, not the whole document.
    node = anchor
    for _ in range(3):
        if isinstance(node.parent, Tag):
            node = node.parent
    return node


def _deal_type(text: str, url: str) -> DealType:
    joined = (text + " " + url).lower()
    return (
        DealType.RENT
        if any(word in joined for word in ("izdavanje", "izdaje", "rent", "renta"))
        else DealType.SALE
    )


def _property_type(text: str, url: str) -> PropertyType:
    joined = (text + " " + url).lower()
    if any(word in joined for word in ("kuća", "kuca", "house", "kuca")):
        return PropertyType.HOUSE
    if any(word in joined for word in ("plac", "zemljište", "zemljiste", "land")):
        return PropertyType.LAND
    if any(word in joined for word in ("poslovni", "lokal", "commercial", "kancelarija")):
        return PropertyType.COMMERCIAL
    return PropertyType.APARTMENT


def _parse_room_count(text: str) -> Decimal | None:
    low = text.lower().replace("č", "c")
    for label, value in ROOMS.items():
        if label.replace("č", "c") in low:
            return _num(value)
    match = re.search(r"([0-9]+(?:[,.][0-9]+)?)\s*(?:sobe|soba|rooms?)", low)
    return _num(match.group(1)) if match else None


def _parse_price(text: str) -> tuple[Decimal | None, CurrencyCode]:
    # Require real thousands groups so a nearby card ID cannot be glued to price.
    number = r"(?:\d{1,3}(?:[ .,'’]\d{3})+(?:[,.]\d{1,2})?|\d+(?:[,.]\d{1,2})?)"
    match = re.search(rf"(?<!\d)({number})\s*(€|eur|rsd|дин|din)(?![A-Za-z])", text, re.I)
    if not match:
        return None, CurrencyCode.EUR
    return _num(match.group(1)), normalize_currency(
        "RSD" if match.group(2).lower() in ("rsd", "дин", "din") else "EUR"
    )


def _parse_area(text: str) -> Decimal | None:
    match = re.search(r"([0-9]+(?:[,.][0-9]+)?)\s*(?:m²|m2|кв\.?\s*м)", text, re.I)
    return _num(match.group(1)) if match else None


class HTMLSourceParser(BaseParser):
    """Visible-HTML card parser. Subclasses provide official page/link patterns."""

    listing_patterns: tuple[str, ...] = ()
    default_scrape_urls: tuple[str, ...] = ()
    max_cards_per_page = 100

    def __init__(
        self,
        integration_mode: IntegrationMode = IntegrationMode.DISABLED,
        rate_limit_rpm: int = 20,
        max_retries: int = 3,
        partner_feed_url: str | None = None,
        partner_api_key: str | None = None,
        scrape_urls: list[str] | None = None,
    ) -> None:
        super().__init__(
            integration_mode=integration_mode,
            rate_limit_rpm=rate_limit_rpm,
            max_retries=max_retries,
            partner_feed_url=partner_feed_url,
            partner_api_key=partner_api_key,
            scrape_urls=scrape_urls,
        )
        self.scrape_urls = scrape_urls or list(self.default_scrape_urls)

    async def fetch_html_listings(self) -> list[NormalizedListing]:
        if self.integration_mode != IntegrationMode.AUTHORIZED_SCRAPE:
            raise ParserComplianceError(
                f"{self.source_code}: HTML scraping requires authorized_scrape mode."
            )
        if not self.scrape_urls:
            raise ParserComplianceError(
                f"{self.source_code}: configure at least one public listing page URL."
            )

        collected: dict[str, NormalizedListing] = {}
        for page_url in self.scrape_urls:
            if not page_url.lower().startswith("https://") or not _same_host(
                page_url, self.base_url
            ):
                raise ParserComplianceError(
                    f"{self.source_code}: listing page must use HTTPS on the source's "
                    f"own domain: {page_url}"
                )
            response = await self.fetch_with_retry(
                page_url, headers={"Accept": "text/html,application/xhtml+xml"}
            )
            content_type = response.headers.get("content-type", "")
            if "html" not in content_type.lower() and "text/plain" not in content_type.lower():
                raise ParserComplianceError(
                    f"{self.source_code}: expected an HTML page at {page_url}."
                )
            soup = BeautifulSoup(response.text, "html.parser")
            if soup.title and any(
                s in _text(soup.title).lower()
                for s in ("just a moment", "access denied", "captcha")
            ):
                raise ParserComplianceError(
                    f"{self.source_code}: access challenge detected; stopping without bypass."
                )
            page_items = self.parse_listing_page(soup, page_url)
            for item in page_items[: self.max_cards_per_page]:
                collected[item.external_id] = item
            logger.info("%s: parsed %d cards from %s", self.source_code, len(page_items), page_url)
        return list(collected.values())

    def parse_listing_page(self, soup: BeautifulSoup, page_url: str) -> list[NormalizedListing]:
        found: dict[str, NormalizedListing] = {}
        patterns = [re.compile(pattern, re.I) for pattern in self.listing_patterns]
        for anchor in soup.find_all("a", href=True):
            href = urljoin(page_url, anchor["href"])
            if not any(pattern.search(href) for pattern in patterns):
                continue
            if not _same_host(href, self.base_url):
                continue
            raw_id = self.extract_external_id(href)
            if not raw_id or raw_id in found:
                continue
            card = _card_for(anchor, self.source_code)
            text = _text(card)
            if not text:
                text = _text(anchor)
            title_node = card.find(["h2", "h3", "h4"])
            if self.source_code == "4zida":
                title_node = card.select_one("p.truncate.font-bold.leading-tight") or title_node
            title = _text(title_node) if title_node else ""
            if self.source_code == "cityexpert" and not title:
                from urllib.parse import urlparse

                slug = urlparse(href).path.rstrip("/").rsplit("/", 1)[-1]
                title = slug.replace("-", " ").capitalize()
            if not title:
                title = _text(anchor)
            if not title or title.lower() in {"pogledaj detaljnije", "detaljnije"}:
                title = f"{self.source_code} listing {raw_id}"
            address = None
            if self.source_code == "4zida":
                address_node = card.select_one("p.truncate.font-bold.leading-tight")
                # This paragraph is the location label on list cards.
                address = _text(address_node) if address_node else None
            else:
                candidates = [
                    part for part in card.stripped_strings if "," in part and len(part) < 100
                ]
                address = candidates[0] if candidates else None
            price, currency = _parse_price(text)
            city = _find_city(text, page_url)
            images = []
            for image in card.find_all("img"):
                src = image.get("src") or image.get("data-src") or image.get("data-original")
                if src and not src.startswith("data:"):
                    images.append(urljoin(page_url, src.split("#", 1)[0]))
            raw = {
                "id": raw_id,
                "url": href,
                "title": title[:500],
                "description": None,
                "deal_type": _deal_type(text, href).value,
                "property_type": _property_type(text, href).value,
                "price": price,
                "currency": currency.value,
                "city": city,
                "district": None,
                "address": address,
                "area_sqm": _parse_area(text),
                "rooms": _parse_room_count(text),
                "floor": None,
                "total_floors": None,
                "images": images,
                "_visible_text": text[:2000],
            }
            found[raw_id] = self.normalize_record(raw)
        return list(found.values())

    def extract_external_id(self, url: str) -> str | None:
        raise NotImplementedError

    def normalize_record(self, raw: dict[str, Any]) -> NormalizedListing:
        raise NotImplementedError


def urlparse_host(url: str) -> str:
    from urllib.parse import urlparse

    return (urlparse(url).hostname or "").lower()


def _same_host(left: str, right: str) -> bool:
    def canonical(host: str) -> str:
        value = urlparse_host(host)
        return value[4:] if value.startswith("www.") else value

    return canonical(left) == canonical(right)
