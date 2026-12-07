import re
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from app.db.enums import CurrencyCode, DealType, IntegrationMode, PropertyType
from app.parsers.base import ParserComplianceError
from app.parsers.html_source import HTMLSourceParser
from app.parsers.schemas import NormalizedListing
from app.parsers.utils import parse_decimal as _parse_decimal

CITY_SLUG_MAP = {
    "beograd": "beograd",
    "belgrade": "beograd",
    "novi sad": "novi-sad",
    "niš": "nis",
    "nis": "nis",
    "subotica": "subotica",
    "kragujevac": "kragujevac",
    "pančevo": "pancevo",
    "pancevo": "pancevo",
    "zrenjanin": "zrenjanin",
    "čačak": "cacak",
    "cacak": "cacak",
    "kraljevo": "kraljevo",
    "užice": "uzice",
    "uzice": "uzice",
    "novi pazar": "novi-pazar",
}


def _to_decimal(value: object) -> Decimal | None:
    return _parse_decimal(value)


class FourZidaAdapter(HTMLSourceParser):
    """Adapter for 4zida.rs supporting authorized partner JSON feeds."""

    source_code = "4zida"
    base_url = "https://www.4zida.rs"
    listing_patterns = (
        r"www\.4zida\.rs/(?:prodaja|izdavanje)-(?:stanova|kuca|kuća|placeva|poslovnog-prostora)/[^?#]+/[a-f0-9]{24}",
    )
    default_scrape_urls = (
        "https://www.4zida.rs/prodaja-stanova/beograd",
        "https://www.4zida.rs/izdavanje-stanova/beograd",
    )

    async def check_availability(self) -> bool:
        if self.integration_mode == IntegrationMode.DISABLED:
            return False
        if self.integration_mode == IntegrationMode.AUTHORIZED_SCRAPE:
            return bool(self.scrape_urls) and all(
                self.is_url_allowed_by_robots(url) for url in self.scrape_urls
            )
        if self.integration_mode == IntegrationMode.PARTNER_FEED and self.partner_feed_url:
            resp = await self.fetch_with_retry(
                self.partner_feed_url,
                headers={"Authorization": f"Bearer {self.partner_api_key}"}
                if self.partner_api_key
                else None,
            )
            return resp.status_code == 200
        return self.is_url_allowed_by_robots(self.base_url)

    def normalize_record(self, raw: dict[str, Any]) -> NormalizedListing:
        deal_raw = str(raw.get("deal_type", "sale")).lower()
        deal_type = DealType.RENT if deal_raw in ("rent", "izdavanje") else DealType.SALE

        prop_raw = str(raw.get("property_type", "apartment")).lower()
        if prop_raw in ("house", "kuca", "kuća"):
            prop_type = PropertyType.HOUSE
        elif prop_raw in ("land", "plac", "zemljiste"):
            prop_type = PropertyType.LAND
        elif prop_raw in ("commercial", "poslovni prostor", "lokal"):
            prop_type = PropertyType.COMMERCIAL
        else:
            prop_type = PropertyType.APARTMENT

        city_name = str(raw.get("city", "")).strip()
        city_slug = CITY_SLUG_MAP.get(city_name.lower())

        currency_raw = str(raw.get("currency", "EUR")).upper()
        currency = CurrencyCode.RSD if currency_raw == "RSD" else CurrencyCode.EUR

        published_at = None
        if raw.get("published_at"):
            try:
                published_at = datetime.fromisoformat(str(raw["published_at"]))
            except ValueError:
                published_at = None

        return NormalizedListing(
            source_code=self.source_code,
            external_id=str(raw["id"]),
            external_url=str(raw["url"]),
            title_sr=str(raw["title"]).strip(),
            description_sr=raw.get("description"),
            deal_type=deal_type,
            property_type=prop_type,
            price=_to_decimal(raw.get("price")),
            currency=currency,
            city_slug=city_slug,
            city_name_sr=city_name or None,
            district_name_sr=raw.get("district"),
            address=raw.get("address"),
            area_sqm=_to_decimal(raw.get("area_sqm")),
            rooms=_to_decimal(raw.get("rooms")),
            floor=raw.get("floor"),
            total_floors=raw.get("total_floors"),
            year_built=raw.get("year_built"),
            condition=raw.get("condition"),
            furnished=raw.get("furnished"),
            heating=raw.get("heating"),
            parking=raw.get("parking"),
            terrace_balcony=raw.get("terrace_balcony"),
            elevator=raw.get("elevator"),
            air_conditioning=raw.get("air_conditioning"),
            media_urls=list(raw.get("images") or []),
            storage_allowed=False,
            latitude=raw.get("latitude"),
            longitude=raw.get("longitude"),
            published_at=published_at or datetime.now(UTC),
            contact_info=None,  # Restricted under ZZPL unless explicitly authorized
            raw_payload=raw,
        )

    def extract_external_id(self, url: str) -> str | None:
        match = re.search(r"([a-f0-9]{24})(?:/|$)", url, re.I)
        return match.group(1).lower() if match else None

    async def fetch_listings(self) -> list[NormalizedListing]:
        if self.integration_mode == IntegrationMode.AUTHORIZED_SCRAPE:
            return await self.fetch_html_listings()
        if self.integration_mode != IntegrationMode.PARTNER_FEED or not self.partner_feed_url:
            raise ParserComplianceError(
                "4zida.rs requires an authorized partner feed URL (PARTNER_FEED mode)."
            )

        headers = (
            {"Authorization": f"Bearer {self.partner_api_key}"} if self.partner_api_key else None
        )
        resp = await self.fetch_with_retry(self.partner_feed_url, headers=headers)
        payload = resp.json()
        records = payload if isinstance(payload, list) else payload.get("items", [])
        return [self.normalize_record(item) for item in records if "id" in item and "url" in item]
