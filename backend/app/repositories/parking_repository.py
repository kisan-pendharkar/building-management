"""Repositories for ParkingSlot and ParkingAllocation models."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.parking import ParkingAllocation, ParkingSlot
from app.repositories.base_repository import BaseRepository


class ParkingSlotRepository(BaseRepository[ParkingSlot]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(ParkingSlot, db)

    async def get_available(
        self, building_id: UUID, slot_type: Optional[str] = None
    ) -> List[ParkingSlot]:
        """Return unoccupied active parking slots for a building."""
        query = select(ParkingSlot).where(
            ParkingSlot.building_id == building_id,
            ParkingSlot.is_occupied == False,
            ParkingSlot.is_active == True,
            ParkingSlot.deleted_at.is_(None),
        )
        if slot_type:
            query = query.where(ParkingSlot.slot_type == slot_type)
        result = await self.db.execute(query.order_by(ParkingSlot.slot_number))
        return list(result.scalars().all())

    async def get_summary(self, building_id: UUID) -> Dict[str, Any]:
        """Return total, occupied, and available parking slot counts."""
        result = await self.db.execute(
            select(ParkingSlot).where(
                ParkingSlot.building_id == building_id,
                ParkingSlot.is_active == True,
                ParkingSlot.deleted_at.is_(None),
            )
        )
        slots = list(result.scalars().all())

        total = len(slots)
        occupied = sum(1 for s in slots if s.is_occupied)
        by_type: Dict[str, Dict[str, int]] = {}
        for s in slots:
            st = str(s.slot_type)
            if st not in by_type:
                by_type[st] = {"total": 0, "occupied": 0, "available": 0}
            by_type[st]["total"] += 1
            if s.is_occupied:
                by_type[st]["occupied"] += 1
            else:
                by_type[st]["available"] += 1

        return {
            "total": total,
            "occupied": occupied,
            "available": total - occupied,
            "by_type": by_type,
        }


class ParkingAllocationRepository(BaseRepository[ParkingAllocation]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(ParkingAllocation, db)

    async def get_by_flat(self, flat_id: UUID) -> List[ParkingAllocation]:
        """Return all active parking allocations for a flat."""
        result = await self.db.execute(
            select(ParkingAllocation).where(
                ParkingAllocation.flat_id == flat_id,
                ParkingAllocation.is_active == True,
                ParkingAllocation.deleted_at.is_(None),
            )
        )
        return list(result.scalars().all())

    async def release(self, allocation_id: UUID) -> ParkingAllocation:
        """Release a parking allocation (set is_active=False) and free the slot."""
        allocation = await self.get_or_404(allocation_id)
        allocation.is_active = False

        # Free the parking slot
        slot_result = await self.db.execute(
            select(ParkingSlot).where(ParkingSlot.id == allocation.slot_id)
        )
        slot = slot_result.scalar_one_or_none()
        if slot:
            slot.is_occupied = False
            slot.assigned_flat_id = None
            self.db.add(slot)

        self.db.add(allocation)
        await self.db.flush()
        await self.db.refresh(allocation)
        return allocation
