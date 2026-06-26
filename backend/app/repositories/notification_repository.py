"""Repository for Notification model operations."""

from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.repositories.base_repository import BaseRepository


class NotificationRepository(BaseRepository[Notification]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Notification, db)

    async def get_user_notifications(
        self, user_id: UUID, unread_only: bool = False
    ) -> List[Notification]:
        """Return notifications for a user, optionally only unread ones."""
        query = select(Notification).where(
            Notification.user_id == user_id,
            Notification.deleted_at.is_(None),
        )
        if unread_only:
            query = query.where(Notification.is_read == False)
        result = await self.db.execute(
            query.order_by(Notification.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_unread_count(self, user_id: UUID) -> int:
        """Return count of unread notifications for a user."""
        result = await self.db.execute(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.is_read == False,
                Notification.deleted_at.is_(None),
            )
        )
        return result.scalar_one()

    async def mark_read(self, notification_id: UUID) -> Notification:
        """Mark a single notification as read."""
        notification = await self.get_or_404(notification_id)
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        self.db.add(notification)
        await self.db.flush()
        await self.db.refresh(notification)
        return notification

    async def mark_all_read(self, user_id: UUID) -> int:
        """Mark all unread notifications for a user as read. Returns count updated."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            update(Notification)
            .where(
                Notification.user_id == user_id,
                Notification.is_read == False,
                Notification.deleted_at.is_(None),
            )
            .values(is_read=True, read_at=now)
        )
        await self.db.flush()
        return result.rowcount

    async def create_bulk(self, notifications: List[Dict[str, Any]]) -> None:
        """Create multiple notification records at once."""
        objs = [Notification(**n) for n in notifications]
        self.db.add_all(objs)
        await self.db.flush()
