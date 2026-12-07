import logging

from fastapi import Depends, HTTPException, status

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db.enums import UserRole
from app.db.models.users import User

audit_logger = logging.getLogger("sph.admin.audit")


def _is_env_admin(telegram_id: int) -> bool:
    raw = get_settings().telegram_admin_ids
    ids = {int(x.strip()) for x in raw.split(",") if x.strip().isdigit()}
    return telegram_id in ids


async def require_moderator(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role in (UserRole.ADMIN, UserRole.MODERATOR) or _is_env_admin(
        current_user.telegram_id
    ):
        return current_user
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Moderator or Administrator role required.",
    )


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role == UserRole.ADMIN or _is_env_admin(current_user.telegram_id):
        return current_user
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Administrator role required.",
    )


def log_admin_action(actor: User, action: str, target: str, details: str = "") -> None:
    audit_logger.info(
        "ADMIN_AUDIT actor_id=%s telegram_id=%s role=%s action=%s target=%s details=%s",
        actor.id,
        actor.telegram_id,
        actor.role.value,
        action,
        target,
        details,
    )
