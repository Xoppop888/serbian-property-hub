import ast
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"


class TestPhase3BackendAPI(unittest.TestCase):
    def test_api_schemas_and_routers_parse_cleanly(self) -> None:
        py_files = list((BACKEND_DIR / "app/api").rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 9)
        for py_file in py_files:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))

    def test_v1_router_includes_all_domain_routers(self) -> None:
        router_text = (BACKEND_DIR / "app/api/v1/router.py").read_text(encoding="utf-8")
        for expected in ("locations_router", "sources_router", "properties_router"):
            self.assertIn(expected, router_text)

    def test_main_mounts_v1_router_and_readiness(self) -> None:
        main_text = (BACKEND_DIR / "app/main.py").read_text(encoding="utf-8")
        self.assertIn("api_v1_router", main_text)
        self.assertIn('"/health"', main_text)
        self.assertIn('"/ready"', main_text)
        self.assertIn("SELECT 1", main_text)

    def test_properties_router_has_required_endpoints(self) -> None:
        props_text = (BACKEND_DIR / "app/api/v1/properties.py").read_text(encoding="utf-8")
        for expected_fn in (
            "list_properties",
            "compare_properties",
            "get_property_detail",
            "report_property",
        ):
            self.assertIn(f"async def {expected_fn}", props_text)


if __name__ == "__main__":
    unittest.main()
