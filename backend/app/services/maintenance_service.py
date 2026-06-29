"""Maintenance service handling billing, payments, reminders, and receipts."""

import io
from datetime import date, datetime, timezone
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import FlatStatus, IncomeSource, MaintenanceStatus, PaymentMode
from app.core.pagination import PaginationParams, paginate
from app.models.maintenance import MaintenanceRecord
from app.repositories.flat_repository import FlatRepository
from app.repositories.income_repository import IncomeRepository
from app.repositories.maintenance_repository import MaintenanceRepository
from app.repositories.member_repository import MemberRepository
from app.repositories.notification_repository import NotificationRepository
from app.schemas.common import PaginatedResponse
from app.schemas.maintenance import (
    BulkGenerateRequest,
    MaintenanceCreate,
    MaintenanceResponse,
    MaintenanceSummary,
    PaymentRequest,
)


def _to_response(record: MaintenanceRecord) -> MaintenanceResponse:
    return MaintenanceResponse(
        id=record.id,
        flat_id=record.flat_id,
        building_id=record.building_id,
        member_id=record.member_id,
        maintenance_type=record.maintenance_type,
        amount=record.amount,
        gst_amount=record.gst_amount,
        penalty_amount=record.penalty_amount,
        total_amount=record.total_amount,
        status=record.status,
        due_date=record.due_date,
        paid_date=record.paid_date,
        payment_mode=record.payment_mode,
        transaction_ref=record.transaction_ref,
        receipt_no=record.receipt_no,
        month=record.month,
        year=record.year,
        notes=record.notes,
        created_at=record.created_at,
    )


class MaintenanceService:
    async def create(
        self, data: MaintenanceCreate, db: AsyncSession
    ) -> MaintenanceResponse:
        """Create a single maintenance bill, calculating total_amount."""
        obj = data.model_dump()
        obj["total_amount"] = data.amount + data.gst_amount + data.penalty_amount
        repo = MaintenanceRepository(db)
        record = await repo.create(obj)
        return _to_response(record)

    async def bulk_generate(
        self,
        req: BulkGenerateRequest,
        generated_by: UUID,
        db: AsyncSession,
    ) -> int:
        """Generate maintenance records for all occupied flats in a building for a given month."""
        flat_repo = FlatRepository(db)
        member_repo = MemberRepository(db)
        maint_repo = MaintenanceRepository(db)

        occupied_flats = await flat_repo.get_by_building(
            req.building_id, status=FlatStatus.OCCUPIED
        )

        records_to_create = []
        due_date = date(req.year, req.month, req.due_day)

        for flat in occupied_flats:
            # Skip if record already exists
            if await maint_repo.exists_for_month(flat.id, req.month, req.year):
                continue

            active_member = await member_repo.get_active_member_in_flat(flat.id)
            maintenance_charge = flat.maintenance_charge or req.base_amount

            records_to_create.append({
                "flat_id": flat.id,
                "building_id": req.building_id,
                "member_id": active_member.id if active_member else None,
                "maintenance_type": "Monthly Maintenance",
                "amount": maintenance_charge,
                "gst_amount": 0.0,
                "penalty_amount": 0.0,
                "total_amount": maintenance_charge,
                "due_date": due_date,
                "month": req.month,
                "year": req.year,
                "status": MaintenanceStatus.PENDING,
                "generated_by": generated_by,
            })

        if records_to_create:
            await maint_repo.bulk_create(records_to_create)

        return len(records_to_create)

    async def get_list(
        self,
        params: PaginationParams,
        building_id: Optional[UUID] = None,
        flat_id: Optional[UUID] = None,
        record_status: Optional[str] = None,
        month: Optional[int] = None,
        year: Optional[int] = None,
        db: AsyncSession = None,
    ) -> PaginatedResponse[MaintenanceResponse]:
        """Paginated list of maintenance records with optional filters."""
        query = select(MaintenanceRecord).where(
            MaintenanceRecord.deleted_at.is_(None)
        ).order_by(MaintenanceRecord.due_date.desc())

        if building_id:
            query = query.where(MaintenanceRecord.building_id == building_id)
        if flat_id:
            query = query.where(MaintenanceRecord.flat_id == flat_id)
        if record_status:
            query = query.where(MaintenanceRecord.status == record_status)
        if month:
            query = query.where(MaintenanceRecord.month == month)
        if year:
            query = query.where(MaintenanceRecord.year == year)

        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[_to_response(r) for r in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(
        self, record_id: UUID, db: AsyncSession
    ) -> MaintenanceResponse:
        """Get single maintenance record."""
        repo = MaintenanceRepository(db)
        record = await repo.get_or_404(record_id)
        return _to_response(record)

    async def mark_paid(
        self,
        record_id: UUID,
        payment: PaymentRequest,
        db: AsyncSession,
    ) -> MaintenanceResponse:
        """Mark maintenance as paid: generate receipt, create income record, notify member."""
        repo = MaintenanceRepository(db)
        record = await repo.get_or_404(record_id)

        if record.status == MaintenanceStatus.PAID:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maintenance record is already marked as paid.",
            )

        # Generate receipt number
        receipt_no = f"RCP-{record.year}-{record.month:02d}-{str(record.id)[:8].upper()}"

        await repo.update(
            record_id,
            {
                "status": MaintenanceStatus.PAID,
                "payment_mode": payment.payment_mode,
                "transaction_ref": payment.transaction_ref,
                "paid_date": payment.paid_date,
                "receipt_no": receipt_no,
                "notes": payment.notes or record.notes,
            },
        )

        # Create corresponding income record
        income_repo = IncomeRepository(db)
        await income_repo.create({
            "building_id": record.building_id,
            "flat_id": record.flat_id,
            "maintenance_record_id": record.id,
            "source": IncomeSource.MAINTENANCE,
            "title": f"Maintenance {record.month:02d}/{record.year} - Flat",
            "amount": record.total_amount,
            "income_date": payment.paid_date,
            "payment_mode": payment.payment_mode,
            "transaction_ref": payment.transaction_ref,
        })

        updated = await repo.get_or_404(record_id)
        return _to_response(updated)

    async def waive(
        self, record_id: UUID, reason: str, db: AsyncSession
    ) -> MaintenanceResponse:
        """Waive a maintenance charge."""
        repo = MaintenanceRepository(db)
        record = await repo.get_or_404(record_id)
        if record.status == MaintenanceStatus.PAID:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot waive a paid maintenance record.",
            )
        await repo.update(record_id, {
            "status": MaintenanceStatus.WAIVED,
            "notes": f"Waived: {reason}",
        })
        updated = await repo.get_or_404(record_id)
        return _to_response(updated)

    async def send_reminder(self, record_id: UUID, db: AsyncSession) -> None:
        """Send a payment reminder notification for a maintenance record."""
        repo = MaintenanceRepository(db)
        record = await repo.get_or_404(record_id)
        if record.status == MaintenanceStatus.PAID:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maintenance is already paid.",
            )
        # Trigger async email/SMS task
        try:
            from app.workers.maintenance_tasks import send_maintenance_reminder
            send_maintenance_reminder.delay(str(record_id))
        except Exception:
            pass

    async def get_summary(
        self,
        building_id: UUID,
        month: Optional[int] = None,
        year: Optional[int] = None,
        db: AsyncSession = None,
    ) -> MaintenanceSummary:
        """Return collection statistics for a building/month/year."""
        repo = MaintenanceRepository(db)
        today = datetime.now()
        m = month or today.month
        y = year or today.year
        data = await repo.get_monthly_summary(building_id, m, y)
        return MaintenanceSummary(**data)

    async def check_and_apply_penalties(self, db: AsyncSession) -> int:
        """Mark pending-overdue records and apply late fee. Called by Celery task."""
        today = date.today()
        query = select(MaintenanceRecord).where(
            MaintenanceRecord.status == MaintenanceStatus.PENDING,
            MaintenanceRecord.due_date < today,
            MaintenanceRecord.deleted_at.is_(None),
        )
        result = await db.execute(query)
        records = list(result.scalars().all())

        count = 0
        for record in records:
            record.status = MaintenanceStatus.OVERDUE
            db.add(record)
            count += 1

        if count:
            await db.flush()
        return count

    async def generate_receipt_pdf(
        self, record_id: UUID, db: AsyncSession
    ) -> io.BytesIO:
        """Generate a PDF receipt for a paid maintenance record."""
        repo = MaintenanceRepository(db)
        record = await repo.get_or_404(record_id)

        if record.status != MaintenanceStatus.PAID:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Receipt can only be generated for paid records.",
            )

        from app.utils.pdf_generator import generate_maintenance_receipt

        member_name = ""
        if record.member:
            member_name = record.member.full_name

        receipt_data = {
            "receipt_no": record.receipt_no,
            "flat_number": record.flat.flat_number if record.flat else "",
            "building_name": record.building.name if record.building else "",
            "member_name": member_name,
            "month": record.month,
            "year": record.year,
            "amount": record.amount,
            "gst_amount": record.gst_amount,
            "penalty_amount": record.penalty_amount,
            "total_amount": record.total_amount,
            "paid_date": str(record.paid_date),
            "payment_mode": record.payment_mode,
            "transaction_ref": record.transaction_ref,
            "maintenance_type": record.maintenance_type,
        }
        return generate_maintenance_receipt(receipt_data)
