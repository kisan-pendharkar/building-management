"""Flat model – an individual dwelling unit inside a building."""

import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import FlatStatus, FlatType
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.member import Member


class Flat(BaseModel):
    """Represents a single apartment / flat unit within a building."""

    __tablename__ = "flats"
    __table_args__ = (
        UniqueConstraint("building_id", "flat_number", name="uq_flat_building_number"),
    )

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    flat_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    floor: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    wing: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    flat_type: Mapped[Optional[FlatType]] = mapped_column(
        String(20),
        nullable=True,
        comment="One of FlatType enum values",
    )
    area_sqft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bedrooms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bathrooms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    status: Mapped[FlatStatus] = mapped_column(
        String(20),
        nullable=False,
        default=FlatStatus.VACANT,
        server_default=FlatStatus.VACANT.value,
    )

    monthly_rent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    maintenance_charge: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    is_for_rent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_for_sale: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    building: Mapped["Building"] = relationship(
        "Building", back_populates="flats", lazy="joined"
    )
    members: Mapped[List["Member"]] = relationship(
        "Member", back_populates="flat", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Flat id={self.id} number={self.flat_number!r} building_id={self.building_id}>"
