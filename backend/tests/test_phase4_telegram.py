import ast
import hashlib
import hmac
import json
import pathlib
import sys
import unittest
from urllib.parse import urlencode

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.bot.i18n import msg  # noqa: E402
from app.core.telegram_auth import (  # noqa: E402
    TelegramAuthError,
    create_access_token,
    validate_telegram_init_data,
    verify_access_token,
)


def _build_signed_init_data(bot_token: str, user_dict: dict, auth_date: int) -> str:
    params = {
        "auth_date": str(auth_date),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": json.dumps(user_dict, separators=(",", ":")),
    }
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(params.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    params["hash"] = hmac.new(
        secret_key,
        data_check_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return urlencode(params)


class TestPhase4TelegramAuthAndBot(unittest.TestCase):
    def setUp(self) -> None:
        self.bot_token = "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
        self.secret_key = "super-secret-test-key"
        self.now_ts = 1_700_000_000

    def test_valid_telegram_init_data(self) -> None:
        init_data = _build_signed_init_data(
            self.bot_token,
            {"id": 99887766, "username": "marko_bg", "first_name": "Marko", "language_code": "sr"},
            auth_date=self.now_ts - 60,
        )
        tg_user = validate_telegram_init_data(
            init_data,
            bot_token=self.bot_token,
            now_ts=self.now_ts,
        )
        self.assertEqual(tg_user.telegram_id, 99887766)
        self.assertEqual(tg_user.username, "marko_bg")
        self.assertEqual(tg_user.language_code, "sr")

    def test_tampered_init_data_rejected(self) -> None:
        init_data = _build_signed_init_data(
            self.bot_token,
            {"id": 99887766, "username": "marko_bg"},
            auth_date=self.now_ts - 60,
        ).replace("99887766", "11111111")
        with self.assertRaises(TelegramAuthError):
            validate_telegram_init_data(init_data, self.bot_token, now_ts=self.now_ts)

    def test_expired_init_data_rejected(self) -> None:
        init_data = _build_signed_init_data(
            self.bot_token,
            {"id": 99887766},
            auth_date=self.now_ts - 100_000,
        )
        with self.assertRaises(TelegramAuthError):
            validate_telegram_init_data(
                init_data,
                self.bot_token,
                max_age_seconds=86400,
                now_ts=self.now_ts,
            )

    def test_access_token_create_and_verify(self) -> None:
        token = create_access_token(
            user_id=42,
            telegram_id=99887766,
            role="user",
            secret_key=self.secret_key,
            expires_in_seconds=3600,
            now_ts=self.now_ts,
        )
        payload = verify_access_token(token, self.secret_key, now_ts=self.now_ts + 100)
        self.assertEqual(payload["sub"], 42)
        self.assertEqual(payload["tg_id"], 99887766)

        with self.assertRaises(TelegramAuthError):
            verify_access_token(token + "tamper", self.secret_key, now_ts=self.now_ts + 100)

        with self.assertRaises(TelegramAuthError):
            verify_access_token(token, self.secret_key, now_ts=self.now_ts + 4000)

    def test_bot_bilingual_messages(self) -> None:
        self.assertIn("Dobrodošli", msg("sr", "welcome"))
        self.assertIn("Добро пожаловать", msg("ru", "welcome"))

    def test_phase4_python_files_parse_cleanly(self) -> None:
        files = [
            BACKEND_DIR / "app/api/deps.py",
            BACKEND_DIR / "app/api/v1/auth.py",
            BACKEND_DIR / "app/api/v1/users.py",
            BACKEND_DIR / "app/api/schemas/user.py",
            BACKEND_DIR / "app/bot/handlers.py",
            BACKEND_DIR / "app/bot/runner.py",
        ]
        for path in files:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


if __name__ == "__main__":
    unittest.main()
