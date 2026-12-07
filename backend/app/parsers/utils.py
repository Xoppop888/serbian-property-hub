from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
import re

from app.db.enums import CurrencyCode, DealType, PropertyType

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


def parse_decimal(value: object) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        cleaned = re.sub(r"[^\d.,]", "", str(value)).replace(",", ".")
        return Decimal(cleaned) if cleaned else None
    except InvalidOperation:
        return None


def normalize_deal_type(raw: object) -> DealType:
    val = str(raw or "sale").strip().lower()
    if val in ("rent", "izdavanje", "zakup"):
        return DealType.RENT
    return DealType.SALE


def normalize_property_type(raw: object) -> PropertyType:
    val = str(raw or "apartment").strip().lower()
    if val in ("house", "kuca", "kuća", "vikendica"):
        return PropertyType.HOUSE
    if val in ("land", "plac", "zemljiste", "zemljište", "njiva"):
        return PropertyType.LAND
    if val in ("commercial", "poslovni prostor", "lokal", "kancelarija", "magacin"):
        return PropertyType.COMMERCIAL
    return PropertyType.APARTMENT


def normalize_currency(raw: object) -> CurrencyCode:
    val = str(raw or "EUR").strip().upper()
    return CurrencyCode.RSD if val == "RSD" else CurrencyCode.EUR


def resolve_city_slug(city_name: str | None) -> str | None:
    if not city_name:
        return None
    return CITY_SLUG_MAP.get(city_name.strip().lower())


def parse_iso_datetime(raw: object) -> datetime:
    if raw:
        try:
            return datetime.fromisoformat(str(raw))
        except ValueError:
            pass
    return datetime.now(UTC)
