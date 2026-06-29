"""Parking models – slots and their allocation to flats / vehicles."""

import uuid
from datetime import date
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import SlotType
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.flat import Flat
    from app.models.member import Member


class ParkingSlot(BaseModel):
    """A physical parking slot in the building premises."""

    __tablename__ = "parking_slots"
    __table_args__ = (
        UniqueConstraint(
            "building_id", "slot_number", name="uq_parking_slot_building_number"
        ),
    )

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    slot_number: Mapped[str] = mapped_column(String(20), nullable=False)
    slot_type: Mapped[SlotType] = mapped_column(
        String(20), nullable=False, default=SlotType.FOUR_WHEELER
    )
    floor_level: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    assigned_flat_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("flats.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    monthly_charge: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    building: Mapped["Building"] = relationship("Building", lazy="joined")
    assigned_flat: Mapped[Optional["Flat"]] = relationship(
        "Flat", foreign_keys=[assigned_flat_id], lazy="joined"
    )
    allocations: Mapped[list["ParkingAllocation"]] = relationship(
        "ParkingAllocation", back_populates="slot", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<ParkingSlot id={self.id} number={self.slot_number!r} type={self.slot_type}>"


class ParkingAllocation(BaseModel):
    """Assignment of a parking slot to a flat / vehicle for a period."""

    __tablename__ = "parking_allocations"

    slot_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("parking_slots.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    flat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("flats.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    member_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("members.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    vehicle_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    vehicle_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    slot: Mapped["ParkingSlot"] = relationship(
        "ParkingSlot", back_populates="allocations", lazy="joined"
    )
    flat: Mapped["Flat"] = relationship("Flat", lazy="joined")
    member: Mapped[Optional["Member"]] = relationship("Member", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<ParkingAllocation id={self.id} slot_id={self.slot_id} "
            f"flat_id={self.flat_id} active={self.is_active}>"
        )
