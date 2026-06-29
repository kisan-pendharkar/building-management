"""Repository for AuditLog model operations."""

from typing import Any, Dict, List, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog


class AuditLogRepository:
    """Repository for the append-only AuditLog table."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, data: Dict[str, Any]) -> AuditLog:
        """Insert a new audit log entry."""
        log = AuditLog(**data)
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        return log

    async def get_multi(
        self,
        filters: Dict[str, Any],
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[AuditLog], int]:
        """Fetch audit logs with optional equality filters and pagination."""
        query = select(AuditLog)
        for field, value in filters.items():
            if hasattr(AuditLog, field) and value is not None:
                query = query.where(getattr(AuditLog, field) == value)

        # Support date range filters
        if "date_from" in filters and filters["date_from"] is not None:
            query = query.where(AuditLog.created_at >= filters["date_from"])
        if "date_to" in filters and filters["date_to"] is not None:
            query = query.where(AuditLog.created_at <= filters["date_to"])

        query = query.order_by(AuditLog.created_at.desc())

        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar_one()

        result = await self.db.execute(query.offset(skip).limit(limit))
        items = list(result.scalars().all())
        return items, total

    async def get_by_id(self, log_id: UUID) -> AuditLog:
        """Fetch a single audit log entry by id."""
        from fastapi import HTTPException, status
        result = await self.db.execute(
            select(AuditLog).where(AuditLog.id == log_id)
        )
        log = result.scalar_one_or_none()
        if log is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"AuditLog with id '{log_id}' not found.",
            )
        return log
