from dataclasses import dataclass
from decimal import Decimal


@dataclass
class SearchFilterSpec:
    deal_type: str | None = None
    property_type: str | None = None
    location_id: int | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    currency: str = "EUR"
    min_area: Decimal | None = None
    max_area: Decimal | None = None
    rooms: Decimal | None = None


@dataclass
class PropertySnapshot:
    deal_type: str
    property_type: str
    location_id: int | None
    price_eur: Decimal | None
    price_rsd: Decimal | None
    area_sqm: Decimal | None
    rooms: Decimal | None


def matches_saved_search(prop: PropertySnapshot, spec: SearchFilterSpec) -> bool:
    if spec.deal_type and prop.deal_type != spec.deal_type:
        return False
    if spec.property_type and prop.property_type != spec.property_type:
        return False
    if spec.location_id is not None and prop.location_id != spec.location_id:
        return False

    price = prop.price_eur if spec.currency == "EUR" else prop.price_rsd
    if spec.min_price is not None and (price is None or price < spec.min_price):
        return False
    if spec.max_price is not None and (price is None or price > spec.max_price):
        return False

    if spec.min_area is not None and (prop.area_sqm is None or prop.area_sqm < spec.min_area):
        return False
    if spec.max_area is not None and (prop.area_sqm is None or prop.area_sqm > spec.max_area):
        return False

    if spec.rooms is not None and (prop.rooms is None or prop.rooms != spec.rooms):
        return False

    return True
