import pathlib
import sys
import unittest
from decimal import Decimal

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.deduplication.engine import (  # noqa: E402
    PropertyCandidate,
    evaluate_deduplication,
    is_suspiciously_cheap,
)


class TestPhase8Deduplication(unittest.TestCase):
    def test_multi_signal_duplicate_merges(self) -> None:
        existing = PropertyCandidate(
            property_id=101,
            deal_type="sale",
            property_type="apartment",
            city_slug="beograd",
            address="Bulevar kralja Aleksandra 72",
            area_sqm=Decimal("64.0"),
            rooms=Decimal("2.5"),
            price_eur=Decimal("185000"),
            latitude=44.8055,
            longitude=20.4765,
            title_sr="Dvoiposoban stan, Vračar, Bulevar kralja Aleksandra",
        )
        incoming = PropertyCandidate(
            property_id=None,
            deal_type="sale",
            property_type="apartment",
            city_slug="beograd",
            address="Bulevar Kralja Aleksandra 72",
            area_sqm=Decimal("65.0"),
            rooms=Decimal("2.5"),
            price_eur=Decimal("188000"),
            latitude=44.8056,
            longitude=20.4766,
            title_sr="Dvoiposoban stan Vracar Bulevar kralja Aleksandra",
        )
        decision = evaluate_deduplication(incoming, [existing])
        self.assertEqual(decision.action, "merge")
        self.assertEqual(decision.matched_property_id, 101)
        self.assertGreaterEqual(len(decision.matched_signals), 3)

    def test_single_matching_signal_never_merges(self) -> None:
        existing = PropertyCandidate(
            property_id=102,
            deal_type="sale",
            property_type="apartment",
            city_slug="beograd",
            address="Cara Dušana 10",
            area_sqm=Decimal("50.0"),
            rooms=Decimal("2.0"),
            price_eur=Decimal("150000"),
        )
        incoming = PropertyCandidate(
            property_id=None,
            deal_type="sale",
            property_type="apartment",
            city_slug="beograd",
            address="Jurija Gagarina 200",
            area_sqm=Decimal("85.0"),
            rooms=Decimal("3.0"),
            price_eur=Decimal("150000"),  # Only price matches
        )
        decision = evaluate_deduplication(incoming, [existing])
        self.assertEqual(decision.action, "create_new")
        self.assertEqual(decision.matched_signals, ["price"])

    def test_borderline_match_goes_to_manual_review(self) -> None:
        existing = PropertyCandidate(
            property_id=103,
            deal_type="sale",
            property_type="apartment",
            city_slug="novi-sad",
            address="Futoška 14",
            area_sqm=Decimal("55.0"),
            rooms=Decimal("2.0"),
            price_eur=Decimal("120000"),
        )
        incoming = PropertyCandidate(
            property_id=None,
            deal_type="sale",
            property_type="apartment",
            city_slug="novi-sad",
            address="Futoška 14",
            area_sqm=Decimal("55.0"),
            rooms=Decimal("3.0"),
            price_eur=Decimal("160000"),
        )
        decision = evaluate_deduplication(incoming, [existing])
        self.assertEqual(decision.action, "review")
        self.assertEqual(decision.matched_property_id, 103)

    def test_photo_hash_ignored_when_storage_not_allowed(self) -> None:
        existing = PropertyCandidate(
            property_id=104,
            deal_type="rent",
            property_type="apartment",
            city_slug="nis",
            photo_hashes={"abc123"},
            storage_allowed=False,
        )
        incoming = PropertyCandidate(
            property_id=None,
            deal_type="rent",
            property_type="apartment",
            city_slug="nis",
            photo_hashes={"abc123"},
            storage_allowed=False,
        )
        decision = evaluate_deduplication(incoming, [existing])
        self.assertNotIn("photo_hash", decision.matched_signals)

    def test_suspiciously_cheap_detection(self) -> None:
        peers = [
            Decimal("2500"),
            Decimal("2600"),
            Decimal("2400"),
            Decimal("2700"),
            Decimal("2550"),
        ]
        # 40,000 EUR / 50 m2 = 800 EUR/m2 (< 45% of 2550 = 1147.5)
        self.assertTrue(is_suspiciously_cheap(Decimal("40000"), Decimal("50"), peers))
        # 125,000 EUR / 50 m2 = 2500 EUR/m2 (normal)
        self.assertFalse(is_suspiciously_cheap(Decimal("125000"), Decimal("50"), peers))


if __name__ == "__main__":
    unittest.main()
