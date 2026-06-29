"""Celery tasks for sending emails and in-app notifications."""

import logging
import uuid
from typing import List

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Task: send maintenance reminder to a single resident
# ---------------------------------------------------------------------------

@celery_app.task(
    name="app.workers.email_tasks.send_maintenance_reminder_task",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def send_maintenance_reminder_task(self, record_id: str) -> dict:
    """Look up a MaintenanceRecord by *record_id* and send a due reminder email.

    Args:
        record_id: UUID string of the :class:`~app.models.maintenance.MaintenanceRecord`.

    Returns:
        Dict with ``status`` and optional ``error`` keys.
    """
    import asyncio

    from sqlalchemy import select

    from app.database import AsyncSessionLocal
    from app.models.maintenance import MaintenanceRecord
    from app.utils.email import send_maintenance_reminder

    async def _run():
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(MaintenanceRecord).where(
                    MaintenanceRecord.id == uuid.UUID(record_id)
                )
            )
            record = result.scalar_one_or_none()
            if record is None:
                logger.warning("MaintenanceRecord %s not found", record_id)
                return {"status": "skipped", "reason": "record not found"}

            # Fetch member email via relationship
            if record.member is None or not record.member.email:
                logger.warning("No email for member on record %s", record_id)
                return {"status": "skipped", "reason": "no member email"}

            member = record.member
            flat_number = record.flat.flat_number if record.flat else "N/A"
            building_name = record.building.name if record.building else "Society"
            due_date_str = record.due_date.strftime("%d %b %Y") if record.due_date else "-"

            ok = send_maintenance_reminder(
                to=member.email,
                first_name=member.first_name,
                flat_number=flat_number,
                amount=record.total_amount,
                due_date=due_date_str,
            )
            return {"status": "sent" if ok else "failed"}

    try:
        return asyncio.get_event_loop().run_until_complete(_run())
    except Exception as exc:
        logger.error("send_maintenance_reminder_task error: %s", exc)
        raise self.retry(exc=exc)


# ---------------------------------------------------------------------------
# Task: bulk in-app / push notifications
# ---------------------------------------------------------------------------

@celery_app.task(
    name="app.workers.email_tasks.send_bulk_notifications_task",
    bind=True,
    max_retries=2,
    default_retry_delay=30,
)
def send_bulk_notifications_task(
    self,
    user_ids: List[str],
    title: str,
    message: str,
    notification_type: str = "GENERAL",
) -> dict:
    """Create in-app :class:`~app.models.notification.Notification` records in bulk.

    Args:
        user_ids:          List of user UUID strings to notify.
        title:             Notification title.
        message:           Notification body.
        notification_type: One of the :class:`~app.constants.enums.NotificationType` values.

    Returns:
        Dict with ``created`` count.
    """
    import asyncio

    from app.constants.enums import NotificationChannel, NotificationType
    from app.database import AsyncSessionLocal
    from app.models.notification import Notification

    async def _run():
        notifications = []
        for uid_str in user_ids:
            try:
                uid = uuid.UUID(uid_str)
            except ValueError:
                logger.warning("Invalid user_id %r – skipping", uid_str)
                continue
            notifications.append(
                Notification(
                    user_id=uid,
                    type=NotificationType(notification_type),
                    title=title,
                    message=message,
                    channel=NotificationChannel.IN_APP,
                )
            )

        if not notifications:
            return {"created": 0}

        async with AsyncSessionLocal() as session:
            session.add_all(notifications)
            await session.commit()

        logger.info("Created %d notifications", len(notifications))
        return {"created": len(notifications)}

    try:
        return asyncio.get_event_loop().run_until_complete(_run())
    except Exception as exc:
        logger.error("send_bulk_notifications_task error: %s", exc)
        raise self.retry(exc=exc)


# ---------------------------------------------------------------------------
# Task: notify all applicable users when a notice is published
# ---------------------------------------------------------------------------

@celery_app.task(
    name="app.workers.email_tasks.send_notice_notification_task",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def send_notice_notification_task(self, notice_id: str) -> dict:
    """Fetch a published :class:`~app.models.notice.Notice` and notify its audience.

    Sends both an in-app notification and an email to all matching residents.

    Args:
        notice_id: UUID string of the Notice.

    Returns:
        Dict with ``notified`` count.
    """
    import asyncio

    from sqlalchemy import select

    from app.constants.enums import (
        MemberType,
        NotificationChannel,
        NotificationType,
    )
    from app.database import AsyncSessionLocal
    from app.models.member import Member
    from app.models.notification import Notification
    from app.models.notice import Notice
    from app.utils.email import send_notice_email

    async def _run():
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Notice).where(Notice.id == uuid.UUID(notice_id))
            )
            notice = result.scalar_one_or_none()
            if notice is None:
                return {"notified": 0, "reason": "notice not found"}

            # Determine which member types to notify
            audience = notice.target_audience.value if notice.target_audience else "ALL"
            member_query = select(Member).where(
                Member.building_id == notice.building_id,
                Member.is_active.is_(True),
                Member.email.isnot(None),
            )
            if audience == "OWNERS":
                member_query = member_query.where(
                    Member.member_type == MemberType.OWNER
                )
            elif audience == "TENANTS":
                member_query = member_query.where(
                    Member.member_type == MemberType.TENANT
                )

            members_result = await session.execute(member_query)
            members = members_result.scalars().all()

            user_ids = [str(m.user_id) for m in members if m.user_id]
            building_name = notice.building.name if notice.building else "Society"

            notifications = [
                Notification(
                    user_id=uuid.UUID(uid),
                    building_id=notice.building_id,
                    type=NotificationType.NOTICE_PUBLISHED,
                    title=notice.title,
                    message=notice.content[:500],
                    channel=NotificationChannel.IN_APP,
                    ref_type="notices",
                    ref_id=notice.id,
                )
                for uid in user_ids
            ]
            session.add_all(notifications)
            await session.commit()

            # Send email asynchronously to each member
            for member in members:
                if member.email:
                    send_notice_email(
                        to=member.email,
                        first_name=member.first_name,
                        notice_title=notice.title,
                        notice_content=notice.content,
                        building_name=building_name,
                    )

            return {"notified": len(notifications)}

    try:
        return asyncio.get_event_loop().run_until_complete(_run())
    except Exception as exc:
        logger.error("send_notice_notification_task error: %s", exc)
        raise self.retry(exc=exc)
