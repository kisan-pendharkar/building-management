"""Income model – a society income / receipt entry."""

import uuid
from datetime import date
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import IncomeSource, PaymentMode
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.flat import Flat
    from app.models.maintenance import MaintenanceRecord


class Income(BaseModel):
    """An incoming payment received by the society."""

    __tablename__ = "incomes"

    # ------------------------------------------------------------------ #
    # Foreign keys
    # ------------------------------------------------------------------ #
    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    flat_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("flats.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    maintenance_record_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("maintenance_records.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Income details
    # ------------------------------------------------------------------ #
    source: Mapped[IncomeSource] = mapped_column(
        String(50), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    income_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    payment_mode: Mapped[Optional[PaymentMode]] = mapped_column(
        String(20), nullable=True
    )
    transaction_ref: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    payer_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    received_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    building: Mapped["Building"] = relationship("Building", lazy="joined")
    flat: Mapped[Optional["Flat"]] = relationship("Flat", lazy="joined")
    maintenance_record: Mapped[Optional["MaintenanceRecord"]] = relationship(
        "MaintenanceRecord", lazy="joined"
    )

    def __repr__(self) -> str:
        return f"<Income id={self.id} source={self.source} amount={self.amount}>"
