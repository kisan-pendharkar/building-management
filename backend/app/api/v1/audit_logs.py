"""Audit log API routes (SUPER_ADMIN only)."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_db_session, require_role
from app.core.pagination import PaginationParams
from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository
from app.schemas.common import PaginatedResponse

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


class AuditLogResponse:
    pass


from pydantic import BaseModel
from datetime import datetime as dt
from typing import Any, Dict


class AuditLogSchema(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    action: str
    resource_type: str
    resource_id: Optional[UUID] = None
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    status: Optional[str] = None
    created_at: dt

    model_config = {"from_attributes": True}


@router.get("", response_model=PaginatedResponse[AuditLogSchema])
async def list_audit_logs(
    params: PaginationParams = Depends(),
    user_id: Optional[UUID] = Query(default=None),
    action: Optional[str] = Query(default=None),
    resource_type: Optional[str] = Query(default=None),
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    current_user=Depends(require_role(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """List audit logs with optional filters (SUPER_ADMIN only)."""
    repo = AuditLogRepository(db)
    filters = {}
    if user_id:
        filters["user_id"] = user_id
    if action:
        filters["action"] = action
    if resource_type:
        filters["resource_type"] = resource_type
    if date_from:
        filters["date_from"] = date_from
    if date_to:
        filters["date_to"] = date_to

    items, total = await repo.get_multi(filters, skip=params.offset, limit=params.limit)
    return PaginatedResponse.create(
        items=[AuditLogSchema.model_validate(l) for l in items],
        total=total,
        page=params.page,
        page_size=params.page_size,
    )


@router.get("/{log_id}", response_model=AuditLogSchema)
async def get_audit_log(
    log_id: UUID,
    current_user=Depends(require_role(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Get a specific audit log entry (SUPER_ADMIN only)."""
    repo = AuditLogRepository(db)
    log = await repo.get_by_id(log_id)
    return AuditLogSchema.model_validate(log)
