import pathlib
import sys
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from bs4 import BeautifulSoup  # noqa: E402

from app.db.enums import IntegrationMode  # noqa: E402
from app.parsers.base import ParserComplianceError  # noqa: E402
from app.parsers.registry import get_adapter  # noqa: E402
from app.parsers.utils import parse_decimal  # noqa: E402


class TestAuthorizedHTMLParsers(unittest.TestCase):
    def test_european_numeric_formats(self):
        self.assertEqual(parse_decimal("245.000"), 245000)
        self.assertEqual(parse_decimal("132.500,50"), 132500.50)
        self.assertEqual(parse_decimal("53,5"), 53.5)

    def test_4zida_listing_card(self):
        markup = (
            '<div class="rounded-xl"><a href="'
            '/prodaja-stanova/beograd/dvosoban-stan/0123456789abcdef01234567">'
            '<p class="truncate font-bold leading-tight">Jurija Gagarina</p>'
            "<p>245.000 €</p><span>77m²</span><span>2.5 sobe</span>"
            "<span>Blok 61, Novi Beograd, Beograd</span></a></div>"
        )
        parser = get_adapter("4zida", integration_mode=IntegrationMode.AUTHORIZED_SCRAPE)
        rows = parser.parse_listing_page(
            BeautifulSoup(markup, "html.parser"), "https://www.4zida.rs/prodaja-stanova/beograd"
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].external_id, "0123456789abcdef01234567")
        self.assertEqual(rows[0].price, 245000)
        self.assertEqual(rows[0].area_sqm, 77)
        self.assertEqual(rows[0].rooms, 2.5)
        self.assertEqual(rows[0].city_slug, "beograd")

    def test_cityexpert_card_does_not_parse_id_as_price(self):
        markup = (
            '<div class="property-card property-card--serp"><a href="'
            "https://cityexpert.rs/prodaja-nekretnina/beograd/"
            '81359/dvosoban-stan-danila-kisa-surcin">'
            "<span>ID 81359</span><span>132.500 €</span>"
            "<span>Prodaja • Stan</span><span>Danila Kiša, Surčin</span>"
            "<span>53 m²</span><span>Dvosoban</span></a></div>"
        )
        parser = get_adapter("cityexpert", integration_mode=IntegrationMode.AUTHORIZED_SCRAPE)
        rows = parser.parse_listing_page(
            BeautifulSoup(markup, "html.parser"), "https://cityexpert.rs/prodaja-nekretnina/beograd"
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].external_id, "81359")
        self.assertEqual(rows[0].price, 132500)
        self.assertEqual(rows[0].area_sqm, 53)
        self.assertEqual(rows[0].rooms, 2)

    def test_html_fetch_requires_authorized_mode(self):
        parser = get_adapter("4zida")
        with self.assertRaises(ParserComplianceError):
            import asyncio

            asyncio.run(parser.fetch_html_listings())


if __name__ == "__main__":
    unittest.main()
