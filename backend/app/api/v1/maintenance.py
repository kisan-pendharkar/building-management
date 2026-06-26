"""Maintenance billing API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.maintenance import (
    BulkGenerateRequest,
    MaintenanceCreate,
    MaintenanceResponse,
    MaintenanceSummary,
    PaymentRequest,
)
from app.services.maintenance_service import MaintenanceService

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])
_service = MaintenanceService()


@router.get("", response_model=PaginatedResponse[MaintenanceResponse])
async def list_maintenance(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    flat_id: Optional[UUID] = Query(default=None),
    status: Optional[str] = Query(default=None),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    year: Optional[int] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List maintenance records with optional filters."""
    return await _service.get_list(
        params, building_id, flat_id, status, month, year, db
    )


@router.post("", response_model=MaintenanceResponse, status_code=201)
async def create_maintenance(
    data: MaintenanceCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a single maintenance bill."""
    return await _service.create(data, db)


@router.post("/bulk-generate", response_model=dict)
async def bulk_generate(
    req: BulkGenerateRequest,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Generate maintenance records for all occupied flats in a building."""
    count = await _service.bulk_generate(req, current_user.id, db)
    return {"generated": count, "message": f"{count} maintenance records created."}


@router.get("/overdue", response_model=PaginatedResponse[MaintenanceResponse])
async def list_overdue(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List all overdue maintenance records."""
    return await _service.get_list(
        params, building_id, None, "OVERDUE", None, None, db
    )


@router.get("/summary", response_model=MaintenanceSummary)
async def get_summary(
    building_id: UUID = Query(...),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    year: Optional[int] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get maintenance collection statistics for a building."""
    return await _service.get_summary(building_id, month, year, db)


@router.get("/{record_id}", response_model=MaintenanceResponse)
async def get_maintenance(
    record_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get maintenance record detail."""
    return await _service.get_by_id(record_id, db)


@router.patch("/{record_id}/pay", response_model=MaintenanceResponse)
async def mark_paid(
    record_id: UUID,
    payment: PaymentRequest,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Record payment for a maintenance bill."""
    return await _service.mark_paid(record_id, payment, db)


@router.patch("/{record_id}/waive", response_model=MaintenanceResponse)
async def waive_maintenance(
    record_id: UUID,
    reason: str = Query(..., min_length=1),
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Waive a maintenance charge."""
    return await _service.waive(record_id, reason, db)


@router.post("/{record_id}/send-reminder", response_model=MessageResponse)
async def send_reminder(
    record_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Send a payment reminder for a pending maintenance record."""
    await _service.send_reminder(record_id, db)
    return MessageResponse(message="Reminder sent successfully.")


@router.get("/{record_id}/receipt")
async def download_receipt(
    record_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Download the PDF receipt for a paid maintenance record."""
    pdf_buffer = await _service.generate_receipt_pdf(record_id, db)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=receipt-{record_id}.pdf"
        },
    )
