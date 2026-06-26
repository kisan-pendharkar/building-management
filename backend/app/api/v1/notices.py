"""Notice board API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.notice import NoticeCreate, NoticeResponse, NoticeUpdate
from app.services.notice_service import NoticeService

router = APIRouter(prefix="/notices", tags=["Notices"])
_service = NoticeService()


@router.get("", response_model=PaginatedResponse[NoticeResponse])
async def list_notices(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    category: Optional[str] = Query(default=None),
    published_only: bool = Query(default=False),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List notices with optional filters."""
    return await _service.get_list(params, building_id, category, published_only, db)


@router.post("", response_model=NoticeResponse, status_code=201)
async def create_notice(
    data: NoticeCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new notice."""
    return await _service.create(data, current_user.id, db)


@router.get("/{notice_id}", response_model=NoticeResponse)
async def get_notice(
    notice_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get notice detail."""
    return await _service.get_by_id(notice_id, db)


@router.put("/{notice_id}", response_model=NoticeResponse)
async def update_notice(
    notice_id: UUID,
    data: NoticeUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update a notice."""
    return await _service.update(notice_id, data, db)


@router.delete("/{notice_id}", response_model=MessageResponse)
async def delete_notice(
    notice_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a notice."""
    await _service.delete(notice_id, db)
    return MessageResponse(message="Notice deleted successfully.")


@router.patch("/{notice_id}/publish", response_model=NoticeResponse)
async def publish_notice(
    notice_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Publish a notice and notify building members."""
    return await _service.publish(notice_id, db)


@router.patch("/{notice_id}/unpublish", response_model=NoticeResponse)
async def unpublish_notice(
    notice_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Unpublish a notice."""
    return await _service.unpublish(notice_id, db)
