"""Complaint service handling ticket lifecycle and notifications."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import ComplaintStatus, NotificationType
from app.core.pagination import PaginationParams, paginate
from app.models.complaint import Complaint
from app.repositories.complaint_repository import ComplaintRepository
from app.repositories.notification_repository import NotificationRepository
from app.repositories.staff_repository import StaffRepository
from app.schemas.common import PaginatedResponse
from app.schemas.complaint import (
    AssignRequest,
    ComplaintCreate,
    ComplaintResponse,
    ComplaintStats,
    ComplaintUpdate,
    StatusUpdateRequest,
)


def _to_response(complaint: Complaint) -> ComplaintResponse:
    assigned_name = None
    if complaint.assigned_staff:
        assigned_name = complaint.assigned_staff.full_name

    member_name = None
    if complaint.member:
        member_name = complaint.member.full_name

    flat_number = None
    if complaint.flat:
        flat_number = complaint.flat.flat_number

    return ComplaintResponse(
        id=complaint.id,
        building_id=complaint.building_id,
        flat_id=complaint.flat_id,
        member_id=complaint.member_id,
        complaint_no=complaint.complaint_no,
        category=complaint.category,
        title=complaint.title,
        description=complaint.description,
        priority=complaint.priority,
        status=complaint.status,
        assigned_to=complaint.assigned_to,
        assigned_to_name=assigned_name,
        member_name=member_name,
        flat_number=flat_number,
        resolution_note=complaint.resolution_note,
        created_at=complaint.created_at,
    )


class ComplaintService:
    async def create(
        self,
        data: ComplaintCreate,
        raised_by: UUID,
        db: AsyncSession,
    ) -> ComplaintResponse:
        """Create a new complaint ticket with auto-generated complaint number."""
        repo = ComplaintRepository(db)
        complaint_no = await repo.generate_complaint_no(data.building_id)
        obj = data.model_dump()
        obj["complaint_no"] = complaint_no
        obj["raised_by"] = raised_by
        obj["status"] = ComplaintStatus.OPEN
        complaint = await repo.create(obj)
        return _to_response(complaint)

    async def get_list(
        self,
        params: PaginationParams,
        building_id: Optional[UUID] = None,
        complaint_status: Optional[str] = None,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        db: AsyncSession = None,
    ) -> PaginatedResponse[ComplaintResponse]:
        """Paginated list of complaints with optional filters."""
        query = select(Complaint).where(
            Complaint.deleted_at.is_(None)
        ).order_by(Complaint.created_at.desc())

        if building_id:
            query = query.where(Complaint.building_id == building_id)
        if complaint_status:
            query = query.where(Complaint.status == complaint_status)
        if category:
            query = query.where(Complaint.category == category)
        if priority:
            query = query.where(Complaint.priority == priority)

        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[_to_response(c) for c in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(
        self, complaint_id: UUID, db: AsyncSession
    ) -> ComplaintResponse:
        """Get complaint detail."""
        repo = ComplaintRepository(db)
        complaint = await repo.get_or_404(complaint_id)
        return _to_response(complaint)

    async def update(
        self, complaint_id: UUID, data: ComplaintUpdate, db: AsyncSession
    ) -> ComplaintResponse:
        """Update complaint fields."""
        repo = ComplaintRepository(db)
        complaint = await repo.update(complaint_id, data.model_dump(exclude_none=True))
        return _to_response(complaint)

    async def assign(
        self, complaint_id: UUID, staff_id: UUID, db: AsyncSession
    ) -> ComplaintResponse:
        """Assign a complaint to a staff member and update status to ASSIGNED."""
        staff_repo = StaffRepository(db)
        await staff_repo.get_or_404(staff_id)

        repo = ComplaintRepository(db)
        complaint = await repo.update(
            complaint_id,
            {
                "assigned_to": staff_id,
                "status": ComplaintStatus.ASSIGNED,
            },
        )

        # Notify the staff member if they have a user account
        staff = await staff_repo.get_or_404(staff_id)
        if staff.user_id:
            notif_repo = NotificationRepository(db)
            await notif_repo.create({
                "user_id": staff.user_id,
                "building_id": complaint.building_id,
                "type": NotificationType.COMPLAINT_UPDATE,
                "title": "New Complaint Assigned",
                "message": f"Complaint {complaint.complaint_no} has been assigned to you.",
                "ref_type": "complaint",
                "ref_id": complaint.id,
            })

        return _to_response(complaint)

    async def update_status(
        self,
        complaint_id: UUID,
        req: StatusUpdateRequest,
        updated_by: UUID,
        db: AsyncSession,
    ) -> ComplaintResponse:
        """Update the lifecycle status of a complaint."""
        repo = ComplaintRepository(db)
        update_data: dict = {"status": req.status}
        if req.resolution_note:
            update_data["resolution_note"] = req.resolution_note
        if req.status in (ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED):
            update_data["resolved_by"] = updated_by
            update_data["resolved_at"] = datetime.now(timezone.utc)

        complaint = await repo.update(complaint_id, update_data)
        return _to_response(complaint)

    async def get_stats(
        self, building_id: UUID, db: AsyncSession
    ) -> ComplaintStats:
        """Return complaint statistics for a building."""
        repo = ComplaintRepository(db)
        data = await repo.get_stats(building_id)
        return ComplaintStats(**data)
