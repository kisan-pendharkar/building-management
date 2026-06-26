"""Notice service for managing building announcements."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import NotificationChannel, NotificationType
from app.core.pagination import PaginationParams, paginate
from app.models.notice import Notice
from app.models.user import User
from app.repositories.notice_repository import NoticeRepository
from app.repositories.notification_repository import NotificationRepository
from app.schemas.common import PaginatedResponse
from app.schemas.notice import NoticeCreate, NoticeResponse, NoticeUpdate


class NoticeService:
    async def create(
        self, data: NoticeCreate, created_by: UUID, db: AsyncSession
    ) -> NoticeResponse:
        """Create a new notice."""
        repo = NoticeRepository(db)
        obj = data.model_dump()
        obj["created_by"] = created_by
        notice = await repo.create(obj)
        return NoticeResponse.model_validate(notice)

    async def get_list(
        self,
        params: PaginationParams,
        building_id: Optional[UUID] = None,
        category: Optional[str] = None,
        published_only: bool = False,
        db: AsyncSession = None,
    ) -> PaginatedResponse[NoticeResponse]:
        """Paginated list of notices with optional filters."""
        query = select(Notice).where(Notice.deleted_at.is_(None)).order_by(
            Notice.created_at.desc()
        )
        if building_id:
            query = query.where(Notice.building_id == building_id)
        if category:
            query = query.where(Notice.category == category)
        if published_only:
            query = query.where(Notice.is_published == True)

        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[NoticeResponse.model_validate(n) for n in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(self, notice_id: UUID, db: AsyncSession) -> NoticeResponse:
        """Get notice by id."""
        repo = NoticeRepository(db)
        notice = await repo.get_or_404(notice_id)
        return NoticeResponse.model_validate(notice)

    async def update(
        self, notice_id: UUID, data: NoticeUpdate, db: AsyncSession
    ) -> NoticeResponse:
        """Update notice fields."""
        repo = NoticeRepository(db)
        notice = await repo.update(notice_id, data.model_dump(exclude_none=True))
        return NoticeResponse.model_validate(notice)

    async def delete(self, notice_id: UUID, db: AsyncSession) -> None:
        """Soft-delete a notice."""
        repo = NoticeRepository(db)
        await repo.soft_delete(notice_id)

    async def publish(self, notice_id: UUID, db: AsyncSession) -> NoticeResponse:
        """Publish a notice and send in-app notifications to target audience."""
        notice_repo = NoticeRepository(db)
        notice = await notice_repo.publish(notice_id)

        # Send notifications to building users
        users_result = await db.execute(
            select(User).where(
                User.building_id == notice.building_id,
                User.is_active == True,
                User.deleted_at.is_(None),
            )
        )
        users = list(users_result.scalars().all())

        notif_repo = NotificationRepository(db)
        notifications = [
            {
                "user_id": u.id,
                "building_id": notice.building_id,
                "type": NotificationType.NOTICE_PUBLISHED,
                "title": f"New Notice: {notice.title}",
                "message": notice.content[:200],
                "ref_type": "notice",
                "ref_id": notice.id,
                "channel": NotificationChannel.IN_APP,
            }
            for u in users
        ]
        if notifications:
            await notif_repo.create_bulk(notifications)

        return NoticeResponse.model_validate(notice)

    async def unpublish(self, notice_id: UUID, db: AsyncSession) -> NoticeResponse:
        """Unpublish a notice."""
        repo = NoticeRepository(db)
        notice = await repo.update(notice_id, {"is_published": False})
        return NoticeResponse.model_validate(notice)
