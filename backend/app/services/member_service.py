"""Member service handling CRUD and move-in/out logic."""

from datetime import date
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import FlatStatus
from app.core.pagination import PaginationParams, paginate
from app.models.member import Member
from app.repositories.flat_repository import FlatRepository
from app.repositories.member_repository import MemberRepository
from app.schemas.common import PaginatedResponse
from app.schemas.member import MemberCreate, MemberResponse, MemberUpdate


def _to_response(member: Member) -> MemberResponse:
    return MemberResponse(
        id=member.id,
        flat_id=member.flat_id,
        building_id=member.building_id,
        first_name=member.first_name,
        last_name=member.last_name,
        email=member.email,
        phone=member.phone,
        alternate_phone=member.alternate_phone,
        member_type=member.member_type,
        move_in_date=member.move_in_date,
        id_proof_type=member.id_proof_type,
        id_proof_number=member.id_proof_number,
        emergency_contact_name=member.emergency_contact_name,
        emergency_contact_phone=member.emergency_contact_phone,
        vehicle_numbers=member.vehicle_numbers,
        is_active=member.is_active,
        flat_number=member.flat.flat_number if member.flat else None,
        created_at=member.created_at,
    )


class MemberService:
    async def create(
        self, data: MemberCreate, db: AsyncSession
    ) -> MemberResponse:
        """Create a member and auto-update flat status to OCCUPIED."""
        flat_repo = FlatRepository(db)
        flat = await flat_repo.get_or_404(data.flat_id)

        member_repo = MemberRepository(db)
        member = await member_repo.create(data.model_dump())

        # Update flat to occupied if currently vacant
        if flat.status == FlatStatus.VACANT:
            await flat_repo.update(flat.id, {"status": FlatStatus.OCCUPIED})

        return _to_response(member)

    async def get_list(
        self,
        params: PaginationParams,
        building_id: Optional[UUID] = None,
        flat_id: Optional[UUID] = None,
        db: AsyncSession = None,
    ) -> PaginatedResponse[MemberResponse]:
        """Paginated list of members with optional filters."""
        query = select(Member).where(Member.deleted_at.is_(None)).order_by(Member.first_name)
        if building_id:
            query = query.where(Member.building_id == building_id)
        if flat_id:
            query = query.where(Member.flat_id == flat_id)

        from app.core.pagination import paginate
        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[_to_response(m) for m in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(self, member_id: UUID, db: AsyncSession) -> MemberResponse:
        """Return member detail."""
        repo = MemberRepository(db)
        member = await repo.get_or_404(member_id)
        return _to_response(member)

    async def update(
        self, member_id: UUID, data: MemberUpdate, db: AsyncSession
    ) -> MemberResponse:
        """Update member fields."""
        repo = MemberRepository(db)
        member = await repo.update(member_id, data.model_dump(exclude_none=True))
        return _to_response(member)

    async def delete(self, member_id: UUID, db: AsyncSession) -> None:
        """Soft-delete a member."""
        repo = MemberRepository(db)
        await repo.soft_delete(member_id)

    async def move_out(
        self, member_id: UUID, move_out_date: date, db: AsyncSession
    ) -> None:
        """Record move-out: deactivate member, update flat status if no active members remain."""
        repo = MemberRepository(db)
        member = await repo.get_or_404(member_id)
        member.is_active = False
        member.move_out_date = move_out_date
        db.add(member)
        await db.flush()

        # Check if any active member remains in the flat
        active_member = await repo.get_active_member_in_flat(member.flat_id)
        if not active_member:
            flat_repo = FlatRepository(db)
            await flat_repo.update(member.flat_id, {"status": FlatStatus.VACANT})

    async def search(
        self,
        query: str,
        building_id: Optional[UUID] = None,
        db: AsyncSession = None,
    ) -> List[MemberResponse]:
        """Search members by name/phone."""
        repo = MemberRepository(db)
        members = await repo.search(query, building_id)
        return [_to_response(m) for m in members]
