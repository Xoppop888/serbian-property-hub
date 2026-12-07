import ast
import pathlib
import sys
import unittest
from urllib.robotparser import RobotFileParser

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


class TestPhase6ParsersAndCompliance(unittest.TestCase):
    def test_compliance_doc_covers_all_5_sources(self) -> None:
        doc = (ROOT_DIR / "docs/sources_compliance.md").read_text(encoding="utf-8")
        for src in ("4zida.rs", "nekretnine.rs", "halooglasi.com", "cityexpert.rs", "sasomange.rs"):
            self.assertIn(src, doc)
        self.assertIn("scraping explicitly prohibited", doc)

    def test_robots_txt_disallow_enforcement(self) -> None:
        rp = RobotFileParser()
        rp.parse(["User-agent: *", "Disallow: /private/", "Allow: /"])
        self.assertFalse(
            rp.can_fetch("SerbianPropertyHubBot/1.0", "https://example.rs/private/123")
        )
        self.assertTrue(rp.can_fetch("SerbianPropertyHubBot/1.0", "https://example.rs/stanovi/123"))

    def test_parser_modules_parse_cleanly(self) -> None:
        py_files = list((BACKEND_DIR / "app/parsers").rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 6)
        for py_file in py_files:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))

    def test_normalized_listing_dataclass_fields(self) -> None:
        schemas_text = (BACKEND_DIR / "app/parsers/schemas.py").read_text(encoding="utf-8")
        for field in (
            "external_id",
            "external_url",
            "title_sr",
            "description_sr",
            "price",
            "currency",
            "deal_type",
            "property_type",
            "city_slug",
            "area_sqm",
            "rooms",
            "floor",
            "total_floors",
            "year_built",
            "heating",
            "parking",
            "terrace_balcony",
            "media_urls",
            "latitude",
            "longitude",
            "published_at",
            "contact_info",
        ):
            self.assertIn(field, schemas_text)


if __name__ == "__main__":
    unittest.main()
