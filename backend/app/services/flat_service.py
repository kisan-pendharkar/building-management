"""Flat service handling CRUD and status management for flats."""

from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import FlatStatus
from app.core.pagination import PaginationParams, paginate
from app.models.flat import Flat
from app.repositories.flat_repository import FlatRepository
from app.repositories.member_repository import MemberRepository
from app.schemas.common import PaginatedResponse
from app.schemas.flat import (
    FlatCreate,
    FlatResponse,
    FlatUpdate,
    FlatWithMember,
    MemberSummary,
)


class FlatService:
    async def create(self, data: FlatCreate, db: AsyncSession) -> FlatResponse:
        """Create a new flat, ensuring flat_number is unique within the building."""
        repo = FlatRepository(db)
        if await repo.get_by_number(data.building_id, data.flat_number):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Flat '{data.flat_number}' already exists in this building.",
            )
        flat = await repo.create(data.model_dump())
        return FlatResponse.model_validate(flat)

    async def get_list(
        self,
        building_id: UUID,
        params: PaginationParams,
        status: Optional[str] = None,
        flat_type: Optional[str] = None,
        db: AsyncSession = None,
    ) -> PaginatedResponse[FlatResponse]:
        """Paginated list of flats with optional filters."""
        query = select(Flat).where(
            Flat.building_id == building_id,
            Flat.deleted_at.is_(None),
        ).order_by(Flat.flat_number)

        if status:
            query = query.where(Flat.status == status)
        if flat_type:
            query = query.where(Flat.flat_type == flat_type)

        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[FlatResponse.model_validate(f) for f in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(self, flat_id: UUID, db: AsyncSession) -> FlatWithMember:
        """Return flat detail with current active member."""
        repo = FlatRepository(db)
        flat = await repo.get_or_404(flat_id)

        member_repo = MemberRepository(db)
        member = await member_repo.get_active_member_in_flat(flat_id)

        response = FlatWithMember.model_validate(flat)
        if member:
            response.current_member = MemberSummary(
                id=member.id,
                first_name=member.first_name,
                last_name=member.last_name,
                phone=member.phone,
                flat_number=flat.flat_number,
                member_type=member.member_type,
            )
        return response

    async def update(
        self, flat_id: UUID, data: FlatUpdate, db: AsyncSession
    ) -> FlatResponse:
        """Update flat details."""
        repo = FlatRepository(db)
        flat = await repo.update(flat_id, data.model_dump(exclude_none=True))
        return FlatResponse.model_validate(flat)

    async def delete(self, flat_id: UUID, db: AsyncSession) -> None:
        """Soft-delete a flat."""
        repo = FlatRepository(db)
        await repo.soft_delete(flat_id)

    async def update_status(
        self, flat_id: UUID, new_status: FlatStatus, db: AsyncSession
    ) -> FlatResponse:
        """Update the occupancy status of a flat."""
        repo = FlatRepository(db)
        flat = await repo.update(flat_id, {"status": new_status})
        return FlatResponse.model_validate(flat)

    async def get_summary(self, building_id: UUID, db: AsyncSession) -> dict:
        """Return flat counts grouped by status and type."""
        repo = FlatRepository(db)
        return await repo.get_summary(building_id)
