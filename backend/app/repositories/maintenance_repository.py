"""Repository for MaintenanceRecord model operations."""

from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.maintenance import MaintenanceRecord
from app.constants.enums import MaintenanceStatus
from app.repositories.base_repository import BaseRepository


class MaintenanceRepository(BaseRepository[MaintenanceRecord]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(MaintenanceRecord, db)

    async def get_by_flat(
        self,
        flat_id: UUID,
        month: Optional[int] = None,
        year: Optional[int] = None,
    ) -> List[MaintenanceRecord]:
        """Get maintenance records for a flat, optionally filtered by month/year."""
        query = select(MaintenanceRecord).where(
            MaintenanceRecord.flat_id == flat_id,
            MaintenanceRecord.deleted_at.is_(None),
        )
        if month:
            query = query.where(MaintenanceRecord.month == month)
        if year:
            query = query.where(MaintenanceRecord.year == year)
        result = await self.db.execute(
            query.order_by(MaintenanceRecord.year.desc(), MaintenanceRecord.month.desc())
        )
        return list(result.scalars().all())

    async def get_overdue(
        self, building_id: Optional[UUID] = None
    ) -> List[MaintenanceRecord]:
        """Get all overdue maintenance records, optionally for a specific building."""
        today = date.today()
        query = select(MaintenanceRecord).where(
            MaintenanceRecord.deleted_at.is_(None),
            MaintenanceRecord.status.in_([
                MaintenanceStatus.PENDING,
                MaintenanceStatus.OVERDUE,
            ]),
            MaintenanceRecord.due_date < today,
        )
        if building_id:
            query = query.where(MaintenanceRecord.building_id == building_id)
        result = await self.db.execute(
            query.order_by(MaintenanceRecord.due_date)
        )
        return list(result.scalars().all())

    async def get_by_status(
        self,
        status: str,
        building_id: Optional[UUID] = None,
    ) -> List[MaintenanceRecord]:
        """Get records by status, optionally scoped to a building."""
        query = select(MaintenanceRecord).where(
            MaintenanceRecord.deleted_at.is_(None),
            MaintenanceRecord.status == status,
        )
        if building_id:
            query = query.where(MaintenanceRecord.building_id == building_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_monthly_summary(
        self, building_id: UUID, month: int, year: int
    ) -> Dict[str, Any]:
        """Return aggregated collection stats for a building/month/year."""
        base = select(MaintenanceRecord).where(
            MaintenanceRecord.building_id == building_id,
            MaintenanceRecord.month == month,
            MaintenanceRecord.year == year,
            MaintenanceRecord.deleted_at.is_(None),
        )

        result = await self.db.execute(base)
        records = list(result.scalars().all())

        total = len(records)
        paid = sum(1 for r in records if r.status == MaintenanceStatus.PAID)
        pending = sum(1 for r in records if r.status == MaintenanceStatus.PENDING)
        overdue = sum(1 for r in records if r.status == MaintenanceStatus.OVERDUE)
        partial = sum(1 for r in records if r.status == MaintenanceStatus.PARTIAL)
        waived = sum(1 for r in records if r.status == MaintenanceStatus.WAIVED)

        total_amount = sum(r.total_amount for r in records)
        paid_amount = sum(
            r.total_amount for r in records if r.status == MaintenanceStatus.PAID
        )
        pending_amount = sum(
            r.total_amount
            for r in records
            if r.status in (MaintenanceStatus.PENDING, MaintenanceStatus.OVERDUE)
        )

        return {
            "total": total,
            "paid": paid,
            "pending": pending,
            "overdue": overdue,
            "partial": partial,
            "waived": waived,
            "total_amount": total_amount,
            "paid_amount": paid_amount,
            "pending_amount": pending_amount,
        }

    async def bulk_create(
        self, records: List[Dict[str, Any]]
    ) -> List[MaintenanceRecord]:
        """Create multiple maintenance records at once."""
        objs = [MaintenanceRecord(**r) for r in records]
        self.db.add_all(objs)
        await self.db.flush()
        for obj in objs:
            await self.db.refresh(obj)
        return objs

    async def exists_for_month(
        self, flat_id: UUID, month: int, year: int
    ) -> bool:
        """Return True if a maintenance record already exists for flat/month/year."""
        result = await self.db.execute(
            select(func.count(MaintenanceRecord.id)).where(
                MaintenanceRecord.flat_id == flat_id,
                MaintenanceRecord.month == month,
                MaintenanceRecord.year == year,
                MaintenanceRecord.deleted_at.is_(None),
            )
        )
        return result.scalar_one() > 0

    async def get_collection_stats(self, building_id: UUID) -> Dict[str, Any]:
        """Return overall collection statistics for a building."""
        result = await self.db.execute(
            select(MaintenanceRecord).where(
                MaintenanceRecord.building_id == building_id,
                MaintenanceRecord.deleted_at.is_(None),
            )
        )
        records = list(result.scalars().all())

        by_status: Dict[str, int] = {}
        for r in records:
            by_status[r.status] = by_status.get(r.status, 0) + 1

        total_amount = sum(r.total_amount for r in records)
        paid_amount = sum(
            r.total_amount for r in records if r.status == MaintenanceStatus.PAID
        )

        return {
            "total_records": len(records),
            "by_status": by_status,
            "total_amount": total_amount,
            "paid_amount": paid_amount,
            "outstanding_amount": total_amount - paid_amount,
        }
