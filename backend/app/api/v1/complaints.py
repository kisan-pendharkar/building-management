"""Complaint management API routes."""

import os
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.complaint import (
    AssignRequest,
    ComplaintCreate,
    ComplaintResponse,
    ComplaintStats,
    ComplaintUpdate,
    StatusUpdateRequest,
)
from app.services.complaint_service import ComplaintService

router = APIRouter(prefix="/complaints", tags=["Complaints"])
_service = ComplaintService()


@router.get("", response_model=PaginatedResponse[ComplaintResponse])
async def list_complaints(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    status: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List complaints with optional filters."""
    return await _service.get_list(params, building_id, status, category, priority, db)


@router.post("", response_model=ComplaintResponse, status_code=201)
async def create_complaint(
    data: ComplaintCreate,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Raise a new complaint."""
    return await _service.create(data, current_user.id, db)


@router.get("/stats", response_model=ComplaintStats)
async def get_stats(
    building_id: UUID = Query(...),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get complaint statistics for a building."""
    return await _service.get_stats(building_id, db)


@router.get("/{complaint_id}", response_model=ComplaintResponse)
async def get_complaint(
    complaint_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get complaint detail."""
    return await _service.get_by_id(complaint_id, db)


@router.put("/{complaint_id}", response_model=ComplaintResponse)
async def update_complaint(
    complaint_id: UUID,
    data: ComplaintUpdate,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Update complaint fields."""
    return await _service.update(complaint_id, data, db)


@router.patch("/{complaint_id}/assign", response_model=ComplaintResponse)
async def assign_complaint(
    complaint_id: UUID,
    data: AssignRequest,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Assign a complaint to a staff member."""
    return await _service.assign(complaint_id, data.staff_id, db)


@router.patch("/{complaint_id}/status", response_model=ComplaintResponse)
async def update_status(
    complaint_id: UUID,
    data: StatusUpdateRequest,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Update the status of a complaint."""
    return await _service.update_status(complaint_id, data, current_user.id, db)


@router.post("/{complaint_id}/attachments")
async def upload_attachment(
    complaint_id: UUID,
    file: UploadFile = File(...),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Upload an attachment for a complaint."""
    from app.repositories.complaint_repository import ComplaintRepository
    repo = ComplaintRepository(db)
    complaint = await repo.get_or_404(complaint_id)

    upload_dir = os.path.join(settings.upload_dir, "complaints", str(complaint_id))
    os.makedirs(upload_dir, exist_ok=True)

    filename = f"{complaint_id}_{file.filename}"
    path = os.path.join(upload_dir, filename)
    contents = await file.read()
    with open(path, "wb") as f:
        f.write(contents)

    attachments = list(complaint.attachments or [])
    attachments.append(path)
    await repo.update(complaint_id, {"attachments": attachments})
    return {"attachment_path": path}
