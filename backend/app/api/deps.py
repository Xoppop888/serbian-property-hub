from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.telegram_auth import TelegramAuthError, verify_access_token
from app.db.models.users import User
from app.db.session import get_db

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    settings = get_settings()
    try:
        payload = verify_access_token(credentials.credentials, settings.secret_key)
        subject = payload.get("sub")
        if not isinstance(subject, str):
            raise TelegramAuthError("Invalid access token subject.")
        user_id = int(subject)
    except (TelegramAuthError, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        ) from exc

    user = (
        await db.execute(
            select(User)
            .where(User.id == user_id, User.is_active.is_(True), User.is_deleted.is_(False))
            .options(selectinload(User.preferences))
        )
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive.",
        )
    return user
