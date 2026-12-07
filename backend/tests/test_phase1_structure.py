import ast
import json
import pathlib
import unittest

import yaml

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]


class TestPhase1RepositoryAndInfrastructure(unittest.TestCase):
    def test_required_directories_exist(self) -> None:
        required_dirs = [
            "backend/app/api",
            "backend/app/core",
            "backend/app/db",
            "backend/app/parsers",
            "backend/app/translation",
            "backend/app/deduplication",
            "backend/app/search",
            "backend/app/notifications",
            "backend/app/bot",
            "backend/app/admin",
            "backend/tests",
            "frontend/src/components",
            "frontend/src/pages",
            "frontend/src/hooks",
            "frontend/src/i18n",
            "frontend/src/services",
            "frontend/src/types",
            "infrastructure/docker",
            "infrastructure/nginx",
            "infrastructure/scripts",
            "docs",
        ]
        for rel_path in required_dirs:
            path = ROOT_DIR / rel_path
            self.assertTrue(path.is_dir(), f"Missing directory: {rel_path}")

    def test_docker_compose_files_valid_yaml(self) -> None:
        compose = yaml.safe_load((ROOT_DIR / "docker-compose.yml").read_text(encoding="utf-8"))
        self.assertIn("services", compose)
        expected_services = {
            "postgres",
            "redis",
            "backend",
            "celery_worker",
            "celery_beat",
            "bot",
            "frontend",
            "nginx",
            "backup",
        }
        self.assertTrue(expected_services.issubset(set(compose["services"].keys())))

        prod = yaml.safe_load((ROOT_DIR / "docker-compose.prod.yml").read_text(encoding="utf-8"))
        self.assertIn("services", prod)
        self.assertIn("nginx", prod["services"])

    def test_github_actions_ci_valid_yaml(self) -> None:
        ci = yaml.safe_load((ROOT_DIR / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
        self.assertIn("jobs", ci)
        self.assertIn("backend", ci["jobs"])
        self.assertIn("frontend", ci["jobs"])

    def test_frontend_json_and_pinned_versions(self) -> None:
        pkg = json.loads((ROOT_DIR / "frontend/package.json").read_text(encoding="utf-8"))
        for section in ("dependencies", "devDependencies"):
            for name, version in pkg.get(section, {}).items():
                self.assertFalse(
                    version.startswith(("^", "~", "*")),
                    f"Frontend package {name} must have pinned version, got {version}",
                )
        tsconfig = json.loads((ROOT_DIR / "frontend/tsconfig.json").read_text(encoding="utf-8"))
        self.assertTrue(tsconfig["compilerOptions"]["strict"])

    def test_backend_requirements_pinned(self) -> None:
        for req_file in ("backend/requirements.txt", "backend/requirements-dev.txt"):
            lines = (ROOT_DIR / req_file).read_text(encoding="utf-8").splitlines()
            for line in lines:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                self.assertIn("==", stripped, f"Unpinned dependency in {req_file}: {stripped}")

    def test_env_example_contains_required_keys(self) -> None:
        env_text = (ROOT_DIR / ".env.example").read_text(encoding="utf-8")
        required_keys = [
            "POSTGRES_DB",
            "POSTGRES_USER",
            "POSTGRES_PASSWORD",
            "DATABASE_URL",
            "REDIS_URL",
            "CELERY_BROKER_URL",
            "TELEGRAM_BOT_TOKEN",
            "TRANSLATION_API_KEY",
            "SECRET_KEY",
            "SENTRY_DSN",
        ]
        for key in required_keys:
            self.assertIn(f"{key}=", env_text, f"Missing {key} in .env.example")

    def test_python_files_parse_cleanly(self) -> None:
        py_files = list((ROOT_DIR / "backend").rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 10)
        for py_file in py_files:
            source = py_file.read_text(encoding="utf-8")
            ast.parse(source, filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
