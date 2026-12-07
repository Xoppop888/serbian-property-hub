import ast
import pathlib
import sys
import unittest
from decimal import Decimal

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.notifications.matcher import (  # noqa: E402
    PropertySnapshot,
    SearchFilterSpec,
    matches_saved_search,
)


class TestPhase11FavoritesAndNotifications(unittest.TestCase):
    def test_saved_search_matches_valid_property(self) -> None:
        prop = PropertySnapshot(
            deal_type="sale",
            property_type="apartment",
            location_id=1,
            price_eur=Decimal("165000"),
            price_rsd=Decimal("19305000"),
            area_sqm=Decimal("62"),
            rooms=Decimal("2.5"),
        )
        spec = SearchFilterSpec(
            deal_type="sale",
            property_type="apartment",
            location_id=1,
            min_price=Decimal("100000"),
            max_price=Decimal("200000"),
            currency="EUR",
            min_area=Decimal("50"),
            rooms=Decimal("2.5"),
        )
        self.assertTrue(matches_saved_search(prop, spec))

    def test_saved_search_rejects_out_of_budget_or_wrong_city(self) -> None:
        prop = PropertySnapshot(
            deal_type="sale",
            property_type="apartment",
            location_id=2,
            price_eur=Decimal("250000"),
            price_rsd=Decimal("29250000"),
            area_sqm=Decimal("80"),
            rooms=Decimal("3.0"),
        )
        spec = SearchFilterSpec(
            deal_type="sale",
            property_type="apartment",
            location_id=1,
            max_price=Decimal("200000"),
            currency="EUR",
        )
        self.assertFalse(matches_saved_search(prop, spec))

    def test_notification_modules_parse_cleanly(self) -> None:
        for py_file in (BACKEND_DIR / "app/notifications").rglob("*.py"):
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
