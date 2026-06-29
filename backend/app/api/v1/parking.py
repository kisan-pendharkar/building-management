"""Parking slot and allocation API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.models.parking import ParkingAllocation, ParkingSlot
from app.repositories.parking_repository import (
    ParkingAllocationRepository,
    ParkingSlotRepository,
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.parking import (
    AllocationCreate,
    AllocationResponse,
    ParkingSlotCreate,
    ParkingSlotResponse,
    ParkingSlotUpdate,
)

router = APIRouter(prefix="/parking", tags=["Parking"])


# ---------------------------------------------------------------------------
# Parking Slots
# ---------------------------------------------------------------------------

@router.get("/slots", response_model=PaginatedResponse[ParkingSlotResponse])
async def list_slots(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List all parking slots."""
    from app.core.pagination import paginate

    query = select(ParkingSlot).where(ParkingSlot.deleted_at.is_(None)).order_by(
        ParkingSlot.slot_number
    )
    if building_id:
        query = query.where(ParkingSlot.building_id == building_id)

    page = await paginate(db, query, params)
    return PaginatedResponse.create(
        items=[ParkingSlotResponse.model_validate(s) for s in page.items],
        total=page.total,
        page=page.page,
        page_size=page.page_size,
    )


@router.post("/slots", response_model=ParkingSlotResponse, status_code=201)
async def create_slot(
    data: ParkingSlotCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new parking slot."""
    repo = ParkingSlotRepository(db)
    slot = await repo.create(data.model_dump())
    return ParkingSlotResponse.model_validate(slot)


@router.get("/slots/available", response_model=list)
async def get_available_slots(
    building_id: UUID = Query(...),
    slot_type: Optional[str] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get available (unoccupied) parking slots."""
    repo = ParkingSlotRepository(db)
    slots = await repo.get_available(building_id, slot_type)
    return [ParkingSlotResponse.model_validate(s) for s in slots]


@router.put("/slots/{slot_id}", response_model=ParkingSlotResponse)
async def update_slot(
    slot_id: UUID,
    data: ParkingSlotUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update a parking slot."""
    repo = ParkingSlotRepository(db)
    slot = await repo.update(slot_id, data.model_dump(exclude_none=True))
    return ParkingSlotResponse.model_validate(slot)


@router.delete("/slots/{slot_id}", response_model=MessageResponse)
async def delete_slot(
    slot_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete a parking slot."""
    repo = ParkingSlotRepository(db)
    await repo.soft_delete(slot_id)
    return MessageResponse(message="Parking slot deleted.")


# ---------------------------------------------------------------------------
# Parking Allocations
# ---------------------------------------------------------------------------

@router.get("/allocations", response_model=PaginatedResponse[AllocationResponse])
async def list_allocations(
    params: PaginationParams = Depends(),
    flat_id: Optional[UUID] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List parking allocations."""
    from app.core.pagination import paginate

    query = select(ParkingAllocation).where(
        ParkingAllocation.deleted_at.is_(None)
    ).order_by(ParkingAllocation.created_at.desc())
    if flat_id:
        query = query.where(ParkingAllocation.flat_id == flat_id)

    page = await paginate(db, query, params)

    items = []
    for a in page.items:
        resp = AllocationResponse(
            id=a.id,
            slot_id=a.slot_id,
            flat_id=a.flat_id,
            member_id=a.member_id,
            vehicle_number=a.vehicle_number,
            vehicle_type=a.vehicle_type,
            start_date=a.start_date,
            end_date=a.end_date,
            is_active=a.is_active,
            slot_number=a.slot.slot_number if a.slot else None,
            flat_number=a.flat.flat_number if a.flat else None,
            member_name=a.member.full_name if a.member else None,
            created_at=a.created_at,
        )
        items.append(resp)

    return PaginatedResponse.create(
        items=items, total=page.total, page=page.page, page_size=page.page_size
    )


@router.post("/allocations", response_model=AllocationResponse, status_code=201)
async def create_allocation(
    data: AllocationCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Assign a parking slot to a flat."""
    slot_repo = ParkingSlotRepository(db)
    slot = await slot_repo.get_or_404(data.slot_id)
    if slot.is_occupied:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Parking slot is already occupied.",
        )
    # Mark slot as occupied
    await slot_repo.update(data.slot_id, {
        "is_occupied": True,
        "assigned_flat_id": data.flat_id,
    })

    alloc_repo = ParkingAllocationRepository(db)
    allocation = await alloc_repo.create(data.model_dump())

    return AllocationResponse(
        id=allocation.id,
        slot_id=allocation.slot_id,
        flat_id=allocation.flat_id,
        member_id=allocation.member_id,
        vehicle_number=allocation.vehicle_number,
        vehicle_type=allocation.vehicle_type,
        start_date=allocation.start_date,
        end_date=allocation.end_date,
        is_active=allocation.is_active,
        slot_number=allocation.slot.slot_number if allocation.slot else None,
        flat_number=allocation.flat.flat_number if allocation.flat else None,
        member_name=allocation.member.full_name if allocation.member else None,
        created_at=allocation.created_at,
    )


@router.get("/allocations/{allocation_id}", response_model=AllocationResponse)
async def get_allocation(
    allocation_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get parking allocation detail."""
    repo = ParkingAllocationRepository(db)
    a = await repo.get_or_404(allocation_id)
    return AllocationResponse(
        id=a.id,
        slot_id=a.slot_id,
        flat_id=a.flat_id,
        member_id=a.member_id,
        vehicle_number=a.vehicle_number,
        vehicle_type=a.vehicle_type,
        start_date=a.start_date,
        end_date=a.end_date,
        is_active=a.is_active,
        slot_number=a.slot.slot_number if a.slot else None,
        flat_number=a.flat.flat_number if a.flat else None,
        member_name=a.member.full_name if a.member else None,
        created_at=a.created_at,
    )


@router.patch("/allocations/{allocation_id}/release", response_model=AllocationResponse)
async def release_allocation(
    allocation_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Release a parking allocation and free the slot."""
    repo = ParkingAllocationRepository(db)
    a = await repo.release(allocation_id)
    return AllocationResponse(
        id=a.id,
        slot_id=a.slot_id,
        flat_id=a.flat_id,
        member_id=a.member_id,
        vehicle_number=a.vehicle_number,
        vehicle_type=a.vehicle_type,
        start_date=a.start_date,
        end_date=a.end_date,
        is_active=a.is_active,
        created_at=a.created_at,
    )


@router.get("/summary")
async def get_parking_summary(
    building_id: UUID = Query(...),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get parking slot summary (total, occupied, available by type)."""
    repo = ParkingSlotRepository(db)
    return await repo.get_summary(building_id)
