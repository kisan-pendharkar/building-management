"""Repository for Staff model operations."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.staff import Staff
from app.repositories.base_repository import BaseRepository


class StaffRepository(BaseRepository[Staff]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Staff, db)

    async def get_by_building(
        self,
        building_id: UUID,
        role: Optional[str] = None,
        active_only: bool = True,
    ) -> List[Staff]:
        """List staff for a building with optional role and active filters."""
        query = select(Staff).where(
            Staff.building_id == building_id,
            Staff.deleted_at.is_(None),
        )
        if role:
            query = query.where(Staff.role == role)
        if active_only:
            query = query.where(Staff.is_active == True)
        result = await self.db.execute(query.order_by(Staff.first_name))
        return list(result.scalars().all())

    async def get_by_employee_id(self, employee_id: str) -> Optional[Staff]:
        """Find a staff member by employee ID."""
        result = await self.db.execute(
            select(Staff).where(
                Staff.employee_id == employee_id,
                Staff.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def generate_employee_id(self, building_id: UUID) -> str:
        """Generate a sequential employee ID like EMP-001 for a building."""
        result = await self.db.execute(
            select(func.count(Staff.id)).where(
                Staff.building_id == building_id,
                Staff.deleted_at.is_(None),
            )
        )
        count = result.scalar_one()
        return f"EMP-{count + 1:03d}"
