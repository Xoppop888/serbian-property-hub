import ast
import pathlib
import sys
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.security_middleware import SlidingWindowRateLimiter  # noqa: E402


class TestPhase13SecurityAndTesting(unittest.TestCase):
    def test_sliding_window_rate_limiter(self) -> None:
        limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=10)
        self.assertTrue(limiter.is_allowed("1.2.3.4", now=100.0))
        self.assertTrue(limiter.is_allowed("1.2.3.4", now=101.0))
        self.assertTrue(limiter.is_allowed("1.2.3.4", now=102.0))
        self.assertFalse(limiter.is_allowed("1.2.3.4", now=103.0))
        # Different IP is unaffected
        self.assertTrue(limiter.is_allowed("5.6.7.8", now=103.0))
        # Window slides past 100.0 at 111.0
        self.assertTrue(limiter.is_allowed("1.2.3.4", now=111.0))

    def test_main_registers_security_middleware(self) -> None:
        main_text = (BACKEND_DIR / "app/main.py").read_text(encoding="utf-8")
        self.assertIn("SecurityHeadersMiddleware", main_text)
        self.assertIn("RateLimitMiddleware", main_text)

    def test_all_backend_python_files_parse_cleanly(self) -> None:
        py_files = list((BACKEND_DIR / "app").rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 35)
        for py_file in py_files:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
