"""Notification API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import NotificationChannel, UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.models.notification import Notification
from app.models.user import User
from app.repositories.notification_repository import NotificationRepository
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.notification import BroadcastRequest, NotificationResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=PaginatedResponse[NotificationResponse])
async def list_notifications(
    params: PaginationParams = Depends(),
    unread_only: bool = Query(default=False),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get paginated notifications for the current user."""
    from app.core.pagination import paginate

    query = select(Notification).where(
        Notification.user_id == current_user.id,
        Notification.deleted_at.is_(None),
    ).order_by(Notification.created_at.desc())

    if unread_only:
        query = query.where(Notification.is_read == False)

    page = await paginate(db, query, params)
    return PaginatedResponse.create(
        items=[NotificationResponse.model_validate(n) for n in page.items],
        total=page.total,
        page=page.page,
        page_size=page.page_size,
    )


@router.get("/unread-count")
async def get_unread_count(
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get count of unread notifications for the current user."""
    repo = NotificationRepository(db)
    count = await repo.get_unread_count(current_user.id)
    return {"unread_count": count}


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_read(
    notification_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Mark a single notification as read."""
    repo = NotificationRepository(db)
    notification = await repo.mark_read(notification_id)
    return NotificationResponse.model_validate(notification)


@router.patch("/read-all", response_model=dict)
async def mark_all_read(
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Mark all notifications as read for the current user."""
    repo = NotificationRepository(db)
    count = await repo.mark_all_read(current_user.id)
    return {"updated": count}


@router.delete("/{notification_id}", response_model=MessageResponse)
async def delete_notification(
    notification_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a notification."""
    repo = NotificationRepository(db)
    await repo.soft_delete(notification_id)
    return MessageResponse(message="Notification deleted.")


@router.post("/broadcast", response_model=dict)
async def broadcast(
    data: BroadcastRequest,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Broadcast a notification to building members (or specific user_ids)."""
    repo = NotificationRepository(db)

    if data.user_ids:
        target_ids = data.user_ids
    else:
        # All active users in the building
        result = await db.execute(
            select(User).where(
                User.building_id == data.building_id,
                User.is_active == True,
                User.deleted_at.is_(None),
            )
        )
        target_ids = [u.id for u in result.scalars().all()]

    notifications = [
        {
            "user_id": uid,
            "building_id": data.building_id,
            "type": data.type,
            "title": data.title,
            "message": data.message,
            "channel": NotificationChannel.IN_APP,
        }
        for uid in target_ids
    ]

    await repo.create_bulk(notifications)
    return {"sent": len(notifications), "message": "Broadcast sent successfully."}
