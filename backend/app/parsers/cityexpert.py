from app.db.enums import IntegrationMode
from app.parsers.base import BaseParser, ParserComplianceError
from app.parsers.schemas import NormalizedListing
from app.parsers.utils import (
    normalize_currency,
    normalize_deal_type,
    normalize_property_type,
    parse_decimal,
    parse_iso_datetime,
    resolve_city_slug,
)


class CityExpertAdapter(BaseParser):
    """
    Adapter for cityexpert.rs.
    Strictly restricted to OFFICIAL_API or PARTNER_FEED with written permission;
    scraping is explicitly prohibited by City Expert Terms of Use.
    """

    source_code = "cityexpert"
    base_url = "https://cityexpert.rs"

    async def check_availability(self) -> bool:
        if self.integration_mode not in (IntegrationMode.OFFICIAL_API, IntegrationMode.PARTNER_FEED):
            return False
        if not self.partner_feed_url:
            return False
        resp = await self.fetch_with_retry(
            self.partner_feed_url,
            headers={"Authorization": f"Bearer {self.partner_api_key}"}
            if self.partner_api_key
            else None,
        )
        return resp.status_code == 200

    def normalize_record(self, raw: dict) -> NormalizedListing:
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

    async def fetch_listings(self) -> list[NormalizedListing]:
        if self.integration_mode not in (IntegrationMode.OFFICIAL_API, IntegrationMode.PARTNER_FEED):
            raise ParserComplianceError(
                "cityexpert.rs scraping is prohibited by ToS; only OFFICIAL_API or PARTNER_FEED is permitted."
            )
        if not self.partner_feed_url:
            raise ParserComplianceError("cityexpert.rs requires an authorized partner API/feed URL.")

        headers = (
            {"Authorization": f"Bearer {self.partner_api_key}"}
            if self.partner_api_key
            else None
        )
        resp = await self.fetch_with_retry(self.partner_feed_url, headers=headers)
        payload = resp.json()
        records = payload if isinstance(payload, list) else payload.get("items", [])
        return [self.normalize_record(r) for r in records if "id" in r and "url" in r]
