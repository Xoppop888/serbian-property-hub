from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin.schemas import (
    AdminLogOut,
    AdminParserJobOut,
    AdminSourceUpdate,
    AdminStatsOut,
    AdminTranslationUpdate,
    AdminUserRoleUpdate,
    CityStatOut,
    DuplicateCandidateOut,
    DuplicateResolveIn,
)
from app.admin.security import log_admin_action, require_admin, require_moderator
from app.api.schemas.common import MessageResponse
from app.api.schemas.source import SourceOut
from app.api.schemas.user import UserOut
from app.db.enums import DuplicateReviewStatus, ListingStatus
from app.db.models.locations import Location
from app.db.models.parsers import ParserJob, ParserLog
from app.db.models.properties import Listing, Property, Translation
from app.db.models.sources import Source
from app.db.models.users import User
from app.db.session import get_db
from app.parsers.tasks import run_enabled_sources

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsOut)
async def get_admin_stats(
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> AdminStatsOut:
    total_properties = (await db.execute(select(func.count(Property.id)))).scalar_one()
    active_properties = (
        await db.execute(
            select(func.count(Property.id)).where(Property.status == ListingStatus.ACTIVE)
        )
    ).scalar_one()
    total_listings = (await db.execute(select(func.count(Listing.id)))).scalar_one()
    total_users = (
        await db.execute(select(func.count(User.id)).where(User.is_deleted.is_(False)))
    ).scalar_one()
    pending_duplicates = (
        await db.execute(
            select(func.count(Listing.id)).where(
                Listing.duplicate_review_status == DuplicateReviewStatus.SUSPECTED
            )
        )
    ).scalar_one()
    recent_errors = (
        await db.execute(
            select(func.count(ParserLog.id)).where(ParserLog.level.in_(["ERROR", "WARNING"]))
        )
    ).scalar_one()

    city_rows = (
        await db.execute(
            select(
                Location.city_slug,
                Location.city_name_sr,
                Location.city_name_ru,
                func.count(Property.id),
                func.avg(Property.price_eur),
            )
            .join(Property, Property.location_id == Location.id, isouter=True)
            .where(Location.district_slug.is_(None))
            .group_by(Location.id)
            .order_by(desc(func.count(Property.id)))
        )
    ).all()

    city_stats = [
        CityStatOut(
            city_slug=row[0],
            city_name_sr=row[1],
            city_name_ru=row[2],
            property_count=row[3] or 0,
            avg_price_eur=row[4],
        )
        for row in city_rows
    ]
    return AdminStatsOut(
        total_properties=total_properties,
        active_properties=active_properties,
        total_listings=total_listings,
        total_users=total_users,
        pending_duplicates=pending_duplicates,
        recent_errors=recent_errors,
        city_stats=city_stats,
    )


@router.get("/sources", response_model=list[SourceOut])
async def admin_list_sources(
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> list[SourceOut]:
    rows = (await db.execute(select(Source).order_by(Source.id.asc()))).scalars().all()
    return [SourceOut.model_validate(r) for r in rows]


@router.patch("/sources/{source_id}", response_model=SourceOut)
async def admin_update_source(
    source_id: int,
    payload: AdminSourceUpdate,
    actor: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> SourceOut:
    src = (await db.execute(select(Source).where(Source.id == source_id))).scalar_one_or_none()
    if not src:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(src, field, val)
    await db.commit()
    await db.refresh(src)
    log_admin_action(
        actor, "update_source", f"source:{src.code}", str(payload.model_dump(exclude_unset=True))
    )
    return SourceOut.model_validate(src)


@router.post("/sources/run", response_model=MessageResponse)
async def admin_trigger_parsers(
    actor: User = Depends(require_admin),
) -> MessageResponse:
    run_enabled_sources.delay()
    log_admin_action(actor, "trigger_parsers", "all_enabled_sources")
    return MessageResponse(message="Parser run queued in background.")


@router.get("/jobs", response_model=list[AdminParserJobOut])
async def admin_list_jobs(
    limit: int = Query(default=30, ge=1, le=100),
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> list[AdminParserJobOut]:
    rows = (
        (await db.execute(select(ParserJob).order_by(desc(ParserJob.id)).limit(limit)))
        .scalars()
        .all()
    )
    return [AdminParserJobOut.model_validate(r) for r in rows]


@router.get("/logs", response_model=list[AdminLogOut])
async def admin_list_logs(
    level: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> list[AdminLogOut]:
    stmt = select(ParserLog)
    if level:
        stmt = stmt.where(ParserLog.level == level.upper())
    rows = (await db.execute(stmt.order_by(desc(ParserLog.id)).limit(limit))).scalars().all()
    return [AdminLogOut.model_validate(r) for r in rows]


@router.get("/duplicates", response_model=list[DuplicateCandidateOut])
async def admin_list_duplicates(
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> list[DuplicateCandidateOut]:
    rows = (
        (
            await db.execute(
                select(Listing)
                .where(Listing.duplicate_review_status == DuplicateReviewStatus.SUSPECTED)
                .order_by(desc(Listing.id))
                .limit(50)
            )
        )
        .scalars()
        .all()
    )
    return [
        DuplicateCandidateOut(
            listing_id=r.id,
            title_sr=r.title_sr,
            external_url=r.external_url,
            property_id=r.property_id,
            suspected_property_id=r.suspected_property_id,
            duplicate_review_status=r.duplicate_review_status,
        )
        for r in rows
    ]


@router.post("/duplicates/{listing_id}/resolve", response_model=MessageResponse)
async def admin_resolve_duplicate(
    listing_id: int,
    payload: DuplicateResolveIn,
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    lst = (await db.execute(select(Listing).where(Listing.id == listing_id))).scalar_one_or_none()
    if not lst:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")

    if payload.action == "confirm" and lst.suspected_property_id:
        lst.property_id = lst.suspected_property_id
        lst.duplicate_review_status = DuplicateReviewStatus.CONFIRMED
    elif payload.action == "distinct":
        lst.suspected_property_id = None
        lst.duplicate_review_status = DuplicateReviewStatus.DISTINCT
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid resolve action"
        )

    await db.commit()
    log_admin_action(actor, "resolve_duplicate", f"listing:{listing_id}", payload.action)
    return MessageResponse(message="Duplicate status updated.")


@router.patch("/translations/{translation_id}", response_model=MessageResponse)
async def admin_update_translation(
    translation_id: int,
    payload: AdminTranslationUpdate,
    actor: User = Depends(require_moderator),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    tr = (
        await db.execute(select(Translation).where(Translation.id == translation_id))
    ).scalar_one_or_none()
    if not tr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Translation not found")

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(tr, field, val)
    await db.commit()
    log_admin_action(actor, "update_translation", f"translation:{translation_id}")
    return MessageResponse(message="Translation updated.")


@router.get("/users", response_model=list[UserOut])
async def admin_list_users(
    actor: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[UserOut]:
    rows = (
        (
            await db.execute(
                select(User).where(User.is_deleted.is_(False)).order_by(desc(User.id)).limit(100)
            )
        )
        .scalars()
        .all()
    )
    return [UserOut.model_validate(u) for u in rows]


@router.patch("/users/{user_id}/role", response_model=UserOut)
async def admin_update_user_role(
    user_id: int,
    payload: AdminUserRoleUpdate,
    actor: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> UserOut:
    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    log_admin_action(actor, "update_user_role", f"user:{user_id}", payload.role.value)
    return UserOut.model_validate(user)
