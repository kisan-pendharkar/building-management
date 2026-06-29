"""Dashboard API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_user, get_db_session
from app.schemas.dashboard import (
    DashboardSummary,
    FinancialOverview,
    MaintenanceDues,
    OccupancyData,
    RecentActivity,
)
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
_service = DashboardService()


@router.get("/summary", response_model=DashboardSummary)
async def get_summary(
    building_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get KPI summary cards for the dashboard."""
    bid = building_id or current_user.building_id
    return await _service.get_summary(bid, db)


@router.get("/financial-overview", response_model=FinancialOverview)
async def get_financial_overview(
    building_id: Optional[UUID] = Query(default=None),
    months: int = Query(default=12, ge=1, le=24),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get monthly income vs expense data for charts."""
    bid = building_id or current_user.building_id
    return await _service.get_financial_overview(bid, months, db)


@router.get("/occupancy-overview", response_model=list)
async def get_occupancy_overview(
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get occupancy breakdown per building."""
    return await _service.get_occupancy_overview(db)


@router.get("/complaint-overview")
async def get_complaint_overview(
    building_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get complaint count by status."""
    bid = building_id or current_user.building_id
    return await _service.get_complaint_overview(bid, db)


@router.get("/recent-activities", response_model=list)
async def get_recent_activities(
    building_id: Optional[UUID] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get the most recent system activities."""
    bid = building_id or current_user.building_id
    return await _service.get_recent_activities(bid, limit, db)


@router.get("/maintenance-dues", response_model=MaintenanceDues)
async def get_maintenance_dues(
    building_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get overdue and upcoming maintenance dues."""
    bid = building_id or current_user.building_id
    return await _service.get_maintenance_dues(bid, db)
