"""Visitor gate-log API routes."""

from datetime import date, datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.models.visitor import Visitor
from app.repositories.visitor_repository import VisitorRepository
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.visitor import CheckoutRequest, VisitorCreate, VisitorResponse

router = APIRouter(prefix="/visitors", tags=["Visitors"])


@router.get("", response_model=PaginatedResponse[VisitorResponse])
async def list_visitors(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    flat_id: Optional[UUID] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List visitor log entries with optional filters."""
    from app.core.pagination import paginate

    query = select(Visitor).where(Visitor.deleted_at.is_(None)).order_by(
        Visitor.check_in_time.desc()
    )
    if building_id:
        query = query.where(Visitor.building_id == building_id)
    if flat_id:
        query = query.where(Visitor.flat_id == flat_id)
    if date_from:
        query = query.where(
            Visitor.check_in_time >= datetime.combine(date_from, datetime.min.time())
        )
    if date_to:
        query = query.where(
            Visitor.check_in_time <= datetime.combine(date_to, datetime.max.time())
        )

    page = await paginate(db, query, params)
    return PaginatedResponse.create(
        items=[VisitorResponse.model_validate(v) for v in page.items],
        total=page.total,
        page=page.page,
        page_size=page.page_size,
    )


@router.post("", response_model=VisitorResponse, status_code=201)
async def log_visitor(
    data: VisitorCreate,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Log a visitor check-in."""
    repo = VisitorRepository(db)
    obj = data.model_dump()
    obj["check_in_time"] = datetime.now(timezone.utc)
    obj["logged_by"] = current_user.id
    visitor = await repo.create(obj)
    return VisitorResponse.model_validate(visitor)


@router.get("/active", response_model=list)
async def get_active_visitors(
    building_id: UUID = Query(...),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get visitors currently checked in."""
    repo = VisitorRepository(db)
    visitors = await repo.get_active_visitors(building_id)
    return [VisitorResponse.model_validate(v) for v in visitors]


@router.get("/stats")
async def get_visitor_stats(
    building_id: UUID = Query(...),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get visit count grouped by purpose."""
    result = await db.execute(
        select(Visitor.purpose, func.count(Visitor.id)).where(
            Visitor.building_id == building_id,
            Visitor.deleted_at.is_(None),
        ).group_by(Visitor.purpose)
    )
    return {row[0] or "Unknown": row[1] for row in result.all()}


@router.get("/{visitor_id}", response_model=VisitorResponse)
async def get_visitor(
    visitor_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get visitor log entry detail."""
    repo = VisitorRepository(db)
    visitor = await repo.get_or_404(visitor_id)
    return VisitorResponse.model_validate(visitor)


@router.patch("/{visitor_id}/checkout", response_model=VisitorResponse)
async def checkout_visitor(
    visitor_id: UUID,
    data: CheckoutRequest,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Record visitor check-out."""
    repo = VisitorRepository(db)
    visitor = await repo.checkout(visitor_id)
    if data.notes:
        visitor = await repo.update(visitor_id, {"notes": data.notes})
    return VisitorResponse.model_validate(visitor)
