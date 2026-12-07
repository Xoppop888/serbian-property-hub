from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.source import SourceOut
from app.db.models.sources import Source
from app.db.session import get_db

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("", response_model=list[SourceOut])
async def list_sources(db: AsyncSession = Depends(get_db)) -> list[SourceOut]:
    stmt = select(Source).order_by(Source.id.asc())
    result = await db.execute(stmt)
    return [SourceOut.model_validate(src) for src in result.scalars().all()]
