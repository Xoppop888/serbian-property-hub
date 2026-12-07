from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.schemas.user import TelegramAuthIn, TelegramAuthOut, UserOut
from app.core.config import get_settings
from app.core.telegram_auth import (
    TelegramAuthError,
    create_access_token,
    validate_telegram_init_data,
)
from app.db.enums import LanguageCode
from app.db.models.users import User, UserPreference
from app.db.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/telegram", response_model=TelegramAuthOut)
async def authenticate_telegram(
    payload: TelegramAuthIn,
    db: AsyncSession = Depends(get_db),
) -> TelegramAuthOut:
    settings = get_settings()
    try:
        tg_user = validate_telegram_init_data(
            init_data=payload.init_data,
            bot_token=settings.telegram_bot_token,
        )
    except TelegramAuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    stmt = (
        select(User)
        .where(User.telegram_id == tg_user.telegram_id)
        .options(selectinload(User.preferences))
    )
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user:
        default_lang = LanguageCode.RU if tg_user.language_code == "ru" else LanguageCode.SR
        user = User(
            telegram_id=tg_user.telegram_id,
            username=tg_user.username,
            first_name=tg_user.first_name,
            last_name=tg_user.last_name,
        )
        db.add(user)
        await db.flush()
        prefs = UserPreference(user_id=user.id, language=default_lang)
        db.add(prefs)
        await db.commit()
        await db.refresh(user, attribute_names=["preferences"])
    else:
        if user.is_deleted or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated.",
            )
        user.username = tg_user.username
        user.first_name = tg_user.first_name
        user.last_name = tg_user.last_name
        await db.commit()
        await db.refresh(user, attribute_names=["preferences"])

    token = create_access_token(
        user_id=user.id,
        telegram_id=user.telegram_id,
        role=user.role.value,
        secret_key=settings.secret_key,
    )
    return TelegramAuthOut(
        access_token=token,
        user=UserOut.model_validate(user),
    )
