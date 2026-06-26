"""Flat CRUD API routes, scoped under /buildings/{building_id}/flats."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.flat import (
    FlatCreate,
    FlatResponse,
    FlatUpdate,
    FlatWithMember,
    StatusUpdate,
)
from app.services.flat_service import FlatService

router = APIRouter(
    prefix="/buildings/{building_id}/flats",
    tags=["Flats"],
)
_service = FlatService()


@router.get("", response_model=PaginatedResponse[FlatResponse])
async def list_flats(
    building_id: UUID,
    params: PaginationParams = Depends(),
    status: Optional[str] = Query(default=None),
    flat_type: Optional[str] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List flats in a building with optional status/type filters."""
    return await _service.get_list(building_id, params, status, flat_type, db)


@router.post("", response_model=FlatResponse, status_code=201)
async def create_flat(
    building_id: UUID,
    data: FlatCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new flat in the building."""
    data.building_id = building_id
    return await _service.create(data, db)


@router.get("/summary")
async def get_flat_summary(
    building_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get flat counts by status and type for the building."""
    return await _service.get_summary(building_id, db)


@router.get("/{flat_id}", response_model=FlatWithMember)
async def get_flat(
    building_id: UUID,
    flat_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get flat detail with current active member."""
    return await _service.get_by_id(flat_id, db)


@router.put("/{flat_id}", response_model=FlatResponse)
async def update_flat(
    building_id: UUID,
    flat_id: UUID,
    data: FlatUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update flat details."""
    return await _service.update(flat_id, data, db)


@router.delete("/{flat_id}", response_model=MessageResponse)
async def delete_flat(
    building_id: UUID,
    flat_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a flat."""
    await _service.delete(flat_id, db)
    return MessageResponse(message="Flat deleted successfully.")


@router.patch("/{flat_id}/status", response_model=FlatResponse)
async def update_flat_status(
    building_id: UUID,
    flat_id: UUID,
    data: StatusUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update the occupancy status of a flat."""
    return await _service.update_status(flat_id, data.status, db)
