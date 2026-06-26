"""Repository for Member model operations."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.member import Member
from app.repositories.base_repository import BaseRepository


class MemberRepository(BaseRepository[Member]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Member, db)

    async def get_by_flat(self, flat_id: UUID) -> List[Member]:
        """Return all non-deleted members for a given flat."""
        result = await self.db.execute(
            select(Member).where(
                Member.flat_id == flat_id,
                Member.deleted_at.is_(None),
            ).order_by(Member.first_name)
        )
        return list(result.scalars().all())

    async def get_by_building(
        self, building_id: UUID, active_only: bool = True
    ) -> List[Member]:
        """Return members in a building, optionally only active ones."""
        query = select(Member).where(
            Member.building_id == building_id,
            Member.deleted_at.is_(None),
        )
        if active_only:
            query = query.where(Member.is_active == True)
        result = await self.db.execute(query.order_by(Member.first_name))
        return list(result.scalars().all())

    async def get_by_email(self, email: str) -> Optional[Member]:
        """Find a member by email address."""
        result = await self.db.execute(
            select(Member).where(
                Member.email == email,
                Member.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_active_member_in_flat(self, flat_id: UUID) -> Optional[Member]:
        """Return the first active member in a flat."""
        result = await self.db.execute(
            select(Member).where(
                Member.flat_id == flat_id,
                Member.is_active == True,
                Member.deleted_at.is_(None),
            ).limit(1)
        )
        return result.scalar_one_or_none()

    async def search(
        self, query: str, building_id: Optional[UUID] = None
    ) -> List[Member]:
        """Search members by name, email, or phone."""
        like = f"%{query}%"
        stmt = select(Member).where(
            Member.deleted_at.is_(None),
            or_(
                Member.first_name.ilike(like),
                Member.last_name.ilike(like),
                Member.email.ilike(like),
                Member.phone.ilike(like),
            ),
        )
        if building_id:
            stmt = stmt.where(Member.building_id == building_id)
        result = await self.db.execute(stmt.order_by(Member.first_name))
        return list(result.scalars().all())
