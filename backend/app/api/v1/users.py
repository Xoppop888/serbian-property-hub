from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.api.schemas.common import MessageResponse
from app.api.schemas.user import UserOut, UserPreferenceOut, UserPreferenceUpdate
from app.db.models.users import User, UserPreference
from app.db.session import get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)


@router.patch("/me/preferences", response_model=UserPreferenceOut)
async def update_my_preferences(
    payload: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserPreferenceOut:
    prefs = current_user.preferences
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(prefs, field, value)

    await db.commit()
    await db.refresh(prefs)
    return UserPreferenceOut.model_validate(prefs)


@router.delete("/me", response_model=MessageResponse)
async def delete_my_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    current_user.is_active = False
    current_user.is_deleted = True
    current_user.deleted_at = datetime.now(UTC)
    current_user.username = None
    current_user.first_name = None
    current_user.last_name = None
    await db.commit()
    return MessageResponse(message="Account deleted and personal data anonymized.")
