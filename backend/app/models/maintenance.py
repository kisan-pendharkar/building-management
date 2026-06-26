"""MaintenanceRecord model – monthly maintenance bill for a flat."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import MaintenanceStatus, PaymentMode
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.flat import Flat
    from app.models.member import Member


class MaintenanceRecord(BaseModel):
    """A single maintenance charge record for a flat in a given month/year."""

    __tablename__ = "maintenance_records"

    # ------------------------------------------------------------------ #
    # Foreign keys
    # ------------------------------------------------------------------ #
    flat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("flats.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    member_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("members.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Bill details
    # ------------------------------------------------------------------ #
    maintenance_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="Monthly Maintenance",
    )
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    gst_amount: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    penalty_amount: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)

    due_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    paid_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    status: Mapped[MaintenanceStatus] = mapped_column(
        String(20),
        nullable=False,
        default=MaintenanceStatus.PENDING,
        index=True,
    )
    payment_mode: Mapped[Optional[PaymentMode]] = mapped_column(
        String(20), nullable=True
    )
    transaction_ref: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    receipt_no: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True, unique=True, index=True
    )

    month: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    generated_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    flat: Mapped["Flat"] = relationship("Flat", lazy="joined")
    building: Mapped["Building"] = relationship("Building", lazy="joined")
    member: Mapped[Optional["Member"]] = relationship("Member", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<MaintenanceRecord id={self.id} flat_id={self.flat_id} "
            f"month={self.month}/{self.year} status={self.status}>"
        )
