import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]


class TestPhase14Deployment(unittest.TestCase):
    def test_deployment_docs_and_ssl_script_exist(self) -> None:
        self.assertTrue((ROOT_DIR / "docs/deployment.md").is_file())
        self.assertTrue((ROOT_DIR / "infrastructure/scripts/init-ssl.sh").is_file())

    def test_readme_documents_migrations_and_seed(self) -> None:
        readme = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("make migrate", readme)
        self.assertIn("app.db.seed", readme)
        self.assertIn("docs/deployment.md", readme)


if __name__ == "__main__":
    unittest.main()
