import ast
import pathlib
import sys
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


class TestPhase7AdditionalAdapters(unittest.TestCase):
    def test_all_5_adapters_in_registry(self) -> None:
        registry_text = (BACKEND_DIR / "app/parsers/registry.py").read_text(encoding="utf-8")
        for code in ("4zida", "nekretnine", "halooglasi", "cityexpert", "sasomange"):
            self.assertIn(f'"{code}":', registry_text)

    def test_cityexpert_prohibits_scraping(self) -> None:
        ce_text = (BACKEND_DIR / "app/parsers/cityexpert.py").read_text(encoding="utf-8")
        self.assertIn("OFFICIAL_API", ce_text)
        self.assertIn("PARTNER_FEED", ce_text)
        self.assertIn("scraping is prohibited by ToS", ce_text)

    def test_utils_city_and_type_normalization(self) -> None:
        utils_text = (BACKEND_DIR / "app/parsers/utils.py").read_text(encoding="utf-8")
        for slug in ("beograd", "novi-sad", "nis", "subotica", "novi-pazar"):
            self.assertIn(slug, utils_text)

    def test_all_phase7_files_parse_cleanly(self) -> None:
        for py_file in (BACKEND_DIR / "app/parsers").rglob("*.py"):
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
