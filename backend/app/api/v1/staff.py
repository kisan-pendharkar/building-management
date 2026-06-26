"""Staff management API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.models.staff import Staff
from app.repositories.staff_repository import StaffRepository
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.staff import StaffCreate, StaffResponse, StaffUpdate
from sqlalchemy import select

router = APIRouter(prefix="/staff", tags=["Staff"])


@router.get("", response_model=PaginatedResponse[StaffResponse])
async def list_staff(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    role: Optional[str] = Query(default=None),
    active_only: bool = Query(default=True),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List staff with optional filters."""
    from app.core.pagination import paginate

    query = select(Staff).where(Staff.deleted_at.is_(None)).order_by(Staff.first_name)
    if building_id:
        query = query.where(Staff.building_id == building_id)
    if role:
        query = query.where(Staff.role == role)
    if active_only:
        query = query.where(Staff.is_active == True)

    page = await paginate(db, query, params)
    return PaginatedResponse.create(
        items=[StaffResponse.model_validate(s) for s in page.items],
        total=page.total,
        page=page.page,
        page_size=page.page_size,
    )


@router.post("", response_model=StaffResponse, status_code=201)
async def create_staff(
    data: StaffCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new staff member."""
    repo = StaffRepository(db)
    employee_id = await repo.generate_employee_id(data.building_id)
    obj = data.model_dump()
    obj["employee_id"] = employee_id
    staff = await repo.create(obj)
    return StaffResponse.model_validate(staff)


@router.get("/{staff_id}", response_model=StaffResponse)
async def get_staff(
    staff_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get staff detail."""
    repo = StaffRepository(db)
    staff = await repo.get_or_404(staff_id)
    return StaffResponse.model_validate(staff)


@router.put("/{staff_id}", response_model=StaffResponse)
async def update_staff(
    staff_id: UUID,
    data: StaffUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update staff details."""
    repo = StaffRepository(db)
    staff = await repo.update(staff_id, data.model_dump(exclude_none=True))
    return StaffResponse.model_validate(staff)


@router.delete("/{staff_id}", response_model=MessageResponse)
async def delete_staff(
    staff_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a staff member."""
    repo = StaffRepository(db)
    await repo.soft_delete(staff_id)
    return MessageResponse(message="Staff member deleted successfully.")


@router.patch("/{staff_id}/deactivate", response_model=StaffResponse)
async def deactivate_staff(
    staff_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Mark a staff member as inactive (left/terminated)."""
    from datetime import date
    repo = StaffRepository(db)
    staff = await repo.update(
        staff_id, {"is_active": False, "leave_date": date.today()}
    )
    return StaffResponse.model_validate(staff)
