from app.db.enums import IntegrationMode
from app.parsers.base import BaseParser
from app.parsers.cityexpert import CityExpertAdapter
from app.parsers.four_zida import FourZidaAdapter
from app.parsers.halooglasi import HaloOglasiAdapter
from app.parsers.nekretnine import NekretnineAdapter
from app.parsers.sasomange import SasomangeAdapter

ADAPTER_REGISTRY: dict[str, type[BaseParser]] = {
    "4zida": FourZidaAdapter,
    "nekretnine": NekretnineAdapter,
    "halooglasi": HaloOglasiAdapter,
    "cityexpert": CityExpertAdapter,
    "sasomange": SasomangeAdapter,
}


def get_adapter(
    source_code: str,
    integration_mode: IntegrationMode = IntegrationMode.DISABLED,
    rate_limit_rpm: int = 20,
    partner_feed_url: str | None = None,
    partner_api_key: str | None = None,
    scrape_urls: list[str] | None = None,
) -> BaseParser | None:
    adapter_cls = ADAPTER_REGISTRY.get(source_code)
    if not adapter_cls:
        return None
    return adapter_cls(
        integration_mode=integration_mode,
        rate_limit_rpm=rate_limit_rpm,
        partner_feed_url=partner_feed_url,
        partner_api_key=partner_api_key,
        scrape_urls=scrape_urls,
    )
