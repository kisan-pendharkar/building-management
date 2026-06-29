"""Member CRUD API routes."""

from datetime import date
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.member import MemberCreate, MemberResponse, MemberUpdate
from app.services.member_service import MemberService

router = APIRouter(prefix="/members", tags=["Members"])
_service = MemberService()


@router.get("", response_model=PaginatedResponse[MemberResponse])
async def list_members(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    flat_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List members with optional building/flat filters."""
    return await _service.get_list(params, building_id, flat_id, db)


@router.post("", response_model=MemberResponse, status_code=201)
async def create_member(
    data: MemberCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new member and update flat status to OCCUPIED."""
    return await _service.create(data, db)


@router.get("/search", response_model=List[MemberResponse])
async def search_members(
    q: str = Query(..., min_length=2, description="Search query"),
    building_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Search members by name or phone."""
    return await _service.search(q, building_id, db)


@router.get("/{member_id}", response_model=MemberResponse)
async def get_member(
    member_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get member detail."""
    return await _service.get_by_id(member_id, db)


@router.put("/{member_id}", response_model=MemberResponse)
async def update_member(
    member_id: UUID,
    data: MemberUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update member details."""
    return await _service.update(member_id, data, db)


@router.delete("/{member_id}", response_model=MessageResponse)
async def delete_member(
    member_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a member."""
    await _service.delete(member_id, db)
    return MessageResponse(message="Member deleted successfully.")


@router.post("/{member_id}/move-out", response_model=MessageResponse)
async def move_out(
    member_id: UUID,
    move_out_date: date = Query(default=None),
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Record move-out for a member and update flat status if no active members remain."""
    from datetime import date as dt
    effective_date = move_out_date or dt.today()
    await _service.move_out(member_id, effective_date, db)
    return MessageResponse(message="Member moved out successfully.")
