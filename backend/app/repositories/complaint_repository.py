"""Repository for Complaint model operations."""

from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.complaint import Complaint
from app.constants.enums import ComplaintStatus
from app.repositories.base_repository import BaseRepository


class ComplaintRepository(BaseRepository[Complaint]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Complaint, db)

    async def get_by_building(
        self,
        building_id: UUID,
        status: Optional[str] = None,
        category: Optional[str] = None,
    ) -> List[Complaint]:
        """Get complaints for a building with optional filters."""
        query = select(Complaint).where(
            Complaint.building_id == building_id,
            Complaint.deleted_at.is_(None),
        )
        if status:
            query = query.where(Complaint.status == status)
        if category:
            query = query.where(Complaint.category == category)
        result = await self.db.execute(
            query.order_by(Complaint.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_member(self, member_id: UUID) -> List[Complaint]:
        """Get all complaints raised by a specific member."""
        result = await self.db.execute(
            select(Complaint).where(
                Complaint.member_id == member_id,
                Complaint.deleted_at.is_(None),
            ).order_by(Complaint.created_at.desc())
        )
        return list(result.scalars().all())

    async def generate_complaint_no(self, building_id: UUID) -> str:
        """Generate a unique sequential complaint number like COMP-2024-001."""
        from datetime import datetime
        year = datetime.now().year
        result = await self.db.execute(
            select(func.count(Complaint.id)).where(
                Complaint.building_id == building_id,
                Complaint.complaint_no.like(f"COMP-{year}-%"),
            )
        )
        count = result.scalar_one()
        return f"COMP-{year}-{count + 1:03d}"

    async def get_stats(self, building_id: UUID) -> Dict[str, Any]:
        """Return complaint counts grouped by status and category."""
        result = await self.db.execute(
            select(Complaint).where(
                Complaint.building_id == building_id,
                Complaint.deleted_at.is_(None),
            )
        )
        records = list(result.scalars().all())

        by_status: Dict[str, int] = {}
        by_category: Dict[str, int] = {}
        for r in records:
            by_status[r.status] = by_status.get(r.status, 0) + 1
            by_category[r.category] = by_category.get(r.category, 0) + 1

        return {
            "total": len(records),
            "open": by_status.get(ComplaintStatus.OPEN, 0),
            "assigned": by_status.get(ComplaintStatus.ASSIGNED, 0),
            "in_progress": by_status.get(ComplaintStatus.IN_PROGRESS, 0),
            "resolved": by_status.get(ComplaintStatus.RESOLVED, 0),
            "closed": by_status.get(ComplaintStatus.CLOSED, 0),
            "rejected": by_status.get(ComplaintStatus.REJECTED, 0),
            "by_category": by_category,
        }

    async def get_assigned_to_staff(self, staff_id: UUID) -> List[Complaint]:
        """Get all complaints assigned to a specific staff member."""
        result = await self.db.execute(
            select(Complaint).where(
                Complaint.assigned_to == staff_id,
                Complaint.deleted_at.is_(None),
            ).order_by(Complaint.created_at.desc())
        )
        return list(result.scalars().all())
