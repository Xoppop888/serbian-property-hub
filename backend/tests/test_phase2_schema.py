import ast
import configparser
import pathlib
import re
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"


class TestPhase2DatabaseAndModels(unittest.TestCase):
    def test_all_15_models_exported(self) -> None:
        init_source = (BACKEND_DIR / "app/db/models/__init__.py").read_text(encoding="utf-8")
        tree = ast.parse(init_source)
        exported: list[str] = []
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "__all__":
                        if isinstance(node.value, ast.List):
                            exported = [
                                elt.value
                                for elt in node.value.elts
                                if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
                            ]
        expected_models = {
            "User",
            "UserPreference",
            "Location",
            "Source",
            "Property",
            "Listing",
            "Translation",
            "PropertyFeature",
            "PropertyMedia",
            "PriceHistory",
            "Favorite",
            "SavedSearch",
            "Notification",
            "ParserJob",
            "ParserLog",
        }
        self.assertTrue(expected_models.issubset(set(exported)))

    def test_alembic_ini_and_initial_migration_tables(self) -> None:
        cfg = configparser.ConfigParser()
        cfg.read(BACKEND_DIR / "alembic.ini", encoding="utf-8")
        self.assertEqual(cfg.get("alembic", "script_location"), "alembic")

        migration_text = (BACKEND_DIR / "alembic/versions/0001_initial_schema.py").read_text(
            encoding="utf-8"
        )
        created_tables = set(re.findall(r'op\.create_table\(\s*"([a-z_]+)"', migration_text))
        dropped_tables = set(re.findall(r'op\.drop_table\(\s*"([a-z_]+)"', migration_text))
        expected_tables = {
            "users",
            "user_preferences",
            "locations",
            "sources",
            "properties",
            "listings",
            "translations",
            "property_features",
            "property_media",
            "price_history",
            "favorites",
            "saved_searches",
            "notifications",
            "parser_jobs",
            "parser_logs",
        }
        self.assertEqual(created_tables, expected_tables)
        self.assertEqual(dropped_tables, expected_tables)

    def test_seed_contains_11_cities_and_5_sources(self) -> None:
        seed_text = (BACKEND_DIR / "app/db/seed.py").read_text(encoding="utf-8")
        expected_cities = [
            "beograd",
            "novi-sad",
            "nis",
            "subotica",
            "kragujevac",
            "pancevo",
            "zrenjanin",
            "cacak",
            "kraljevo",
            "uzice",
            "novi-pazar",
        ]
        for slug in expected_cities:
            self.assertIn(f'"{slug}"', seed_text, f"Missing city {slug} in seed.py")

        expected_sources = ["4zida", "nekretnine", "halooglasi", "cityexpert", "sasomange"]
        for code in expected_sources:
            self.assertIn(f'"{code}"', seed_text, f"Missing source {code} in seed.py")

    def test_all_db_and_alembic_python_files_parse_cleanly(self) -> None:
        py_files = list((BACKEND_DIR / "app/db").rglob("*.py")) + list(
            (BACKEND_DIR / "alembic").rglob("*.py")
        )
        self.assertGreaterEqual(len(py_files), 10)
        for py_file in py_files:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
