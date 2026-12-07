from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.api.schemas.common import MessageResponse
from app.api.schemas.property import PropertyCardOut
from app.api.v1.properties import _build_property_card
from app.db.models.properties import Listing, Property
from app.db.models.user_actions import Favorite
from app.db.models.users import User
from app.db.session import get_db

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=list[PropertyCardOut])
async def list_favorites(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[PropertyCardOut]:
    stmt = (
        select(Property)
        .join(Favorite, Favorite.property_id == Property.id)
        .where(Favorite.user_id == current_user.id)
        .options(
            selectinload(Property.location),
            selectinload(Property.media),
            selectinload(Property.listings).selectinload(Listing.source),
            selectinload(Property.listings).selectinload(Listing.translations),
        )
        .order_by(Favorite.created_at.desc())
    )
    props = (await db.execute(stmt)).scalars().unique().all()
    return [_build_property_card(p) for p in props]


@router.post("/{property_id}", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def add_favorite(
    property_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    prop = (
        await db.execute(select(Property.id).where(Property.id == property_id))
    ).scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

    existing = (
        await db.execute(
            select(Favorite).where(
                Favorite.user_id == current_user.id,
                Favorite.property_id == property_id,
            )
        )
    ).scalar_one_or_none()
    if not existing:
        db.add(Favorite(user_id=current_user.id, property_id=property_id))
        await db.commit()

    return MessageResponse(message="Added to favorites.")


@router.delete("/{property_id}", response_model=MessageResponse)
async def remove_favorite(
    property_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    await db.execute(
        delete(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.property_id == property_id,
        )
    )
    await db.commit()
    return MessageResponse(message="Removed from favorites.")
