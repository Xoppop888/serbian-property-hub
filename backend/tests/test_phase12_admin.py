import ast
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"


class TestPhase12AdminPanel(unittest.TestCase):
    def test_admin_rbac_and_audit_present(self) -> None:
        sec_text = (BACKEND_DIR / "app/admin/security.py").read_text(encoding="utf-8")
        self.assertIn("require_moderator", sec_text)
        self.assertIn("require_admin", sec_text)
        self.assertIn("log_admin_action", sec_text)

    def test_admin_router_exposes_all_endpoints(self) -> None:
        router_text = (BACKEND_DIR / "app/admin/router.py").read_text(encoding="utf-8")
        for endpoint in (
            '"/stats"',
            '"/sources"',
            '"/sources/{source_id}"',
            '"/sources/run"',
            '"/jobs"',
            '"/logs"',
            '"/duplicates"',
            '"/duplicates/{listing_id}/resolve"',
            '"/translations/{translation_id}"',
            '"/users"',
            '"/users/{user_id}/role"',
        ):
            self.assertIn(endpoint, router_text)

    def test_admin_frontend_page_exists(self) -> None:
        self.assertTrue((ROOT_DIR / "frontend/src/pages/AdminPage.tsx").is_file())

    def test_admin_modules_parse_cleanly(self) -> None:
        for py_file in (BACKEND_DIR / "app/admin").rglob("*.py"):
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
