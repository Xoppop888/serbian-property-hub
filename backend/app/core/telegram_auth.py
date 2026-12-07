import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import cast
from urllib.parse import parse_qsl


class TelegramAuthError(ValueError):
    """Raised when Telegram WebApp initData or session token validation fails."""


@dataclass(frozen=True)
class TelegramUserData:
    telegram_id: int
    username: str | None
    first_name: str | None
    last_name: str | None
    language_code: str | None
    auth_date: int


def validate_telegram_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86400,
    now_ts: int | None = None,
) -> TelegramUserData:
    if not init_data or not bot_token:
        raise TelegramAuthError("Missing initData or bot token.")

    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        raise TelegramAuthError("Missing hash in Telegram initData.")

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise TelegramAuthError("Invalid Telegram initData signature.")

    try:
        auth_date = int(parsed.get("auth_date", "0"))
    except ValueError as exc:
        raise TelegramAuthError("Invalid auth_date in Telegram initData.") from exc

    current_ts = now_ts if now_ts is not None else int(time.time())
    if auth_date <= 0 or (current_ts - auth_date) > max_age_seconds:
        raise TelegramAuthError("Telegram initData has expired.")

    user_raw = parsed.get("user")
    if not user_raw:
        raise TelegramAuthError("Missing user payload in Telegram initData.")

    try:
        user_obj = json.loads(user_raw)
        telegram_id = int(user_obj["id"])
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise TelegramAuthError("Malformed user JSON in Telegram initData.") from exc

    return TelegramUserData(
        telegram_id=telegram_id,
        username=user_obj.get("username"),
        first_name=user_obj.get("first_name"),
        last_name=user_obj.get("last_name"),
        language_code=user_obj.get("language_code"),
        auth_date=auth_date,
    )


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(
    user_id: int,
    telegram_id: int,
    role: str,
    secret_key: str,
    expires_in_seconds: int = 604800,
    now_ts: int | None = None,
) -> str:
    current_ts = now_ts if now_ts is not None else int(time.time())
    payload = {
        "sub": user_id,
        "tg_id": telegram_id,
        "role": role,
        "iat": current_ts,
        "exp": current_ts + expires_in_seconds,
    }
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(secret_key.encode("utf-8"), payload_b64.encode("ascii"), hashlib.sha256).digest()
    return f"{payload_b64}.{_b64url_encode(sig)}"


def verify_access_token(
    token: str,
    secret_key: str,
    now_ts: int | None = None,
) -> dict[str, object]:
    try:
        payload_b64, sig_b64 = token.split(".", 1)
    except ValueError as exc:
        raise TelegramAuthError("Malformed access token.") from exc

    expected_sig = hmac.new(
        secret_key.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    if not hmac.compare_digest(_b64url_encode(expected_sig), sig_b64):
        raise TelegramAuthError("Invalid access token signature.")

    try:
        payload = cast(
            dict[str, object],
            json.loads(_b64url_decode(payload_b64).decode("utf-8")),
        )
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TelegramAuthError("Invalid access token payload.") from exc

    current_ts = now_ts if now_ts is not None else int(time.time())
    expiry = payload.get("exp", 0)
    if not isinstance(expiry, int) or expiry < current_ts:
        raise TelegramAuthError("Access token has expired.")

    return payload
