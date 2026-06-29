"""Celery tasks for maintenance billing automation."""

import logging
import uuid
from datetime import date

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Task: mark overdue records and dispatch reminders
# ---------------------------------------------------------------------------

@celery_app.task(
    name="app.workers.maintenance_tasks.check_overdue_maintenance",
    bind=True,
    max_retries=2,
    default_retry_delay=120,
)
def check_overdue_maintenance(self) -> dict:
    """Find all unpaid maintenance records past their due date,
    update their status to OVERDUE, and trigger reminder emails.

    Returns:
        Dict with ``updated`` count and ``reminders_queued`` count.
    """
    import asyncio

    from sqlalchemy import select

    from app.constants.enums import MaintenanceStatus
    from app.database import AsyncSessionLocal
    from app.models.maintenance import MaintenanceRecord

    async def _run():
        today = date.today()
        updated = 0
        reminders_queued = 0

        async with AsyncSessionLocal() as session:
            # Fetch PENDING records whose due_date has already passed
            result = await session.execute(
                select(MaintenanceRecord).where(
                    MaintenanceRecord.status == MaintenanceStatus.PENDING,
                    MaintenanceRecord.due_date < today,
                    MaintenanceRecord.deleted_at.is_(None),
                )
            )
            records = result.scalars().all()

            for record in records:
                record.status = MaintenanceStatus.OVERDUE
                updated += 1

                # Queue a reminder email (fire-and-forget, best effort)
                try:
                    from app.workers.email_tasks import send_maintenance_reminder_task

                    send_maintenance_reminder_task.delay(str(record.id))
                    reminders_queued += 1
                except Exception as e:
                    logger.warning("Could not queue reminder for record %s: %s", record.id, e)

            await session.commit()

        logger.info(
            "check_overdue_maintenance: updated=%d, reminders_queued=%d",
            updated,
            reminders_queued,
        )
        return {"updated": updated, "reminders_queued": reminders_queued}

    try:
        return asyncio.get_event_loop().run_until_complete(_run())
    except Exception as exc:
        logger.error("check_overdue_maintenance error: %s", exc)
        raise self.retry(exc=exc)


# ---------------------------------------------------------------------------
# Task: generate monthly bills for a building
# ---------------------------------------------------------------------------

@celery_app.task(
    name="app.workers.maintenance_tasks.generate_monthly_bills_task",
    bind=True,
    max_retries=2,
    default_retry_delay=60,
)
def generate_monthly_bills_task(
    self,
    building_id: str,
    month: int,
    year: int,
) -> dict:
    """Create MaintenanceRecord rows for all active flats in a building.

    Skips flats that already have a record for the given month/year.

    Args:
        building_id: UUID string of the target building.
        month:       Billing month (1–12).
        year:        Billing year.

    Returns:
        Dict with ``created`` and ``skipped`` counts.
    """
    import asyncio
    from datetime import timedelta

    from sqlalchemy import and_, select

    from app.constants.enums import FlatStatus, MaintenanceStatus
    from app.database import AsyncSessionLocal
    from app.models.flat import Flat
    from app.models.maintenance import MaintenanceRecord
    from app.models.member import Member

    async def _run():
        building_uuid = uuid.UUID(building_id)
        created = 0
        skipped = 0

        # Due date: 10th of the billing month
        try:
            due_date = date(year, month, 10)
        except ValueError:
            logger.error("Invalid month/year: %d/%d", month, year)
            return {"created": 0, "skipped": 0, "error": "invalid date"}

        async with AsyncSessionLocal() as session:
            # Get all occupied flats in the building
            flats_result = await session.execute(
                select(Flat).where(
                    Flat.building_id == building_uuid,
                    Flat.status == FlatStatus.OCCUPIED,
                    Flat.deleted_at.is_(None),
                )
            )
            flats = flats_result.scalars().all()

            for flat in flats:
                # Skip if a record already exists for this flat / month / year
                exists_result = await session.execute(
                    select(MaintenanceRecord).where(
                        and_(
                            MaintenanceRecord.flat_id == flat.id,
                            MaintenanceRecord.month == month,
                            MaintenanceRecord.year == year,
                            MaintenanceRecord.deleted_at.is_(None),
                        )
                    )
                )
                if exists_result.scalar_one_or_none() is not None:
                    skipped += 1
                    continue

                # Determine primary member (owner preferred)
                member_result = await session.execute(
                    select(Member).where(
                        Member.flat_id == flat.id,
                        Member.is_active.is_(True),
                        Member.deleted_at.is_(None),
                    )
                )
                member = member_result.scalars().first()

                base_amount = flat.maintenance_charge or 0.0
                gst = round(base_amount * 0.18, 2)  # 18% GST
                total = round(base_amount + gst, 2)

                record = MaintenanceRecord(
                    flat_id=flat.id,
                    building_id=building_uuid,
                    member_id=member.id if member else None,
                    maintenance_type="Monthly Maintenance",
                    amount=base_amount,
                    gst_amount=gst,
                    penalty_amount=0.0,
                    total_amount=total,
                    due_date=due_date,
                    status=MaintenanceStatus.PENDING,
                    month=month,
                    year=year,
                    receipt_no=_generate_receipt_no(flat.flat_number, month, year),
                )
                session.add(record)
                created += 1

            await session.commit()

        logger.info(
            "generate_monthly_bills_task: building=%s %d/%d created=%d skipped=%d",
            building_id,
            month,
            year,
            created,
            skipped,
        )
        return {"created": created, "skipped": skipped}

    try:
        return asyncio.get_event_loop().run_until_complete(_run())
    except Exception as exc:
        logger.error("generate_monthly_bills_task error: %s", exc)
        raise self.retry(exc=exc)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _generate_receipt_no(flat_number: str, month: int, year: int) -> str:
    """Produce a deterministic-looking receipt number.

    Format: ``REC-FLAT-MMYYYY-XXXX`` where XXXX is a short random hex.
    """
    import random
    import string

    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    flat_clean = flat_number.replace("/", "-").replace(" ", "")
    return f"REC-{flat_clean}-{month:02d}{year}-{suffix}"
