"""Income management API routes."""

from datetime import date
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.income import (
    IncomeCreate,
    IncomeResponse,
    IncomeSummary,
    IncomeUpdate,
)
from app.services.income_service import IncomeService

router = APIRouter(prefix="/income", tags=["Income"])
_service = IncomeService()


@router.get("", response_model=PaginatedResponse[IncomeResponse])
async def list_income(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    source: Optional[str] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List income records with optional filters."""
    return await _service.get_list(params, building_id, source, date_from, date_to, db)


@router.post("", response_model=IncomeResponse, status_code=201)
async def create_income(
    data: IncomeCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new income record."""
    return await _service.create(data, current_user.id, db)


@router.get("/summary", response_model=IncomeSummary)
async def get_summary(
    building_id: UUID = Query(...),
    year: Optional[int] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get income summary by source and monthly trend."""
    from datetime import datetime
    y = year or datetime.now().year
    return await _service.get_summary(building_id, y, db)


@router.get("/{income_id}", response_model=IncomeResponse)
async def get_income(
    income_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get income record detail."""
    return await _service.get_by_id(income_id, db)


@router.put("/{income_id}", response_model=IncomeResponse)
async def update_income(
    income_id: UUID,
    data: IncomeUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update an income record."""
    return await _service.update(income_id, data, db)


@router.delete("/{income_id}", response_model=MessageResponse)
async def delete_income(
    income_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete an income record."""
    await _service.delete(income_id, db)
    return MessageResponse(message="Income record deleted successfully.")
