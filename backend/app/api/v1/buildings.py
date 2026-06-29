"""Building CRUD API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import (
    get_current_active_user,
    get_db_session,
    require_role,
)
from app.core.pagination import PaginationParams
from app.schemas.building import (
    BuildingCreate,
    BuildingResponse,
    BuildingUpdate,
    BuildingWithStats,
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.services.building_service import BuildingService

router = APIRouter(prefix="/buildings", tags=["Buildings"])
_service = BuildingService()


@router.get("", response_model=PaginatedResponse[BuildingResponse])
async def list_buildings(
    params: PaginationParams = Depends(),
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """List all buildings (paginated)."""
    return await _service.get_list(params, db)


@router.post("", response_model=BuildingResponse, status_code=201)
async def create_building(
    data: BuildingCreate,
    current_user=Depends(require_role(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new building."""
    return await _service.create(data, current_user.id, db)


@router.get("/{building_id}", response_model=BuildingWithStats)
async def get_building(
    building_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Get a building with occupancy and financial statistics."""
    return await _service.get_by_id(building_id, db)


@router.put("/{building_id}", response_model=BuildingResponse)
async def update_building(
    building_id: UUID,
    data: BuildingUpdate,
    current_user=Depends(require_role(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update building details."""
    return await _service.update(building_id, data, db)


@router.delete("/{building_id}", response_model=MessageResponse)
async def delete_building(
    building_id: UUID,
    current_user=Depends(require_role(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a building."""
    await _service.delete(building_id, db)
    return MessageResponse(message="Building deleted successfully.")


@router.post("/{building_id}/logo", response_model=dict)
async def upload_logo(
    building_id: UUID,
    file: UploadFile = File(...),
    current_user=Depends(require_role(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Upload or replace the building logo."""
    path = await _service.upload_logo(building_id, file, db)
    return {"logo_path": path}
