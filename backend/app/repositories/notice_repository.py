"""Repository for Notice model operations."""

from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notice import Notice
from app.repositories.base_repository import BaseRepository


class NoticeRepository(BaseRepository[Notice]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Notice, db)

    async def get_published(
        self, building_id: UUID, audience: str = "ALL"
    ) -> List[Notice]:
        """Get all published notices for a building, optionally filtered by audience."""
        query = select(Notice).where(
            Notice.building_id == building_id,
            Notice.is_published == True,
            Notice.deleted_at.is_(None),
        )
        if audience and audience.upper() != "ALL":
            from app.constants.enums import NoticeAudience
            query = query.where(
                Notice.target_audience.in_([audience.upper(), NoticeAudience.ALL.value])
            )
        result = await self.db.execute(
            query.order_by(Notice.publish_date.desc())
        )
        return list(result.scalars().all())

    async def get_active(self, building_id: UUID) -> List[Notice]:
        """Get published notices that have not expired."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(Notice).where(
                Notice.building_id == building_id,
                Notice.is_published == True,
                Notice.deleted_at.is_(None),
                (Notice.expiry_date.is_(None)) | (Notice.expiry_date > now),
            ).order_by(Notice.publish_date.desc())
        )
        return list(result.scalars().all())

    async def publish(self, notice_id: UUID) -> Notice:
        """Publish a notice by setting is_published=True and publish_date."""
        notice = await self.get_or_404(notice_id)
        notice.is_published = True
        if not notice.publish_date:
            notice.publish_date = datetime.now(timezone.utc)
        self.db.add(notice)
        await self.db.flush()
        await self.db.refresh(notice)
        return notice
