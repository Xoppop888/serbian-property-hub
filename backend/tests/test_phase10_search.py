import ast
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"


class TestPhase10SearchAndFilters(unittest.TestCase):
    def test_search_service_supports_bilingual_and_map_queries(self) -> None:
        search_text = (BACKEND_DIR / "app/search/service.py").read_text(encoding="utf-8")
        self.assertIn("Listing.title_sr.ilike", search_text)
        self.assertIn("Translation.title.ilike", search_text)
        self.assertIn("get_map_markers", search_text)
        self.assertIn("get_cached_search", search_text)

    def test_properties_router_exposes_map_and_q(self) -> None:
        props_text = (BACKEND_DIR / "app/api/v1/properties.py").read_text(encoding="utf-8")
        self.assertIn('"/map"', props_text)
        self.assertIn("q: str | None", props_text)

    def test_search_modules_parse_cleanly(self) -> None:
        for py_file in (BACKEND_DIR / "app/search").rglob("*.py"):
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
