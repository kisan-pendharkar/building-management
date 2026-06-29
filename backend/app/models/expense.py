"""Expense model – a society expenditure entry."""

import uuid
from datetime import date
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import ExpenseCategory, ExpenseStatus, PaymentMode
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building


class Expense(BaseModel):
    """An outgoing payment made by the society."""

    __tablename__ = "expenses"

    # ------------------------------------------------------------------ #
    # Foreign keys
    # ------------------------------------------------------------------ #
    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Expense details
    # ------------------------------------------------------------------ #
    category: Mapped[ExpenseCategory] = mapped_column(
        String(50), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    amount: Mapped[float] = mapped_column(Float, nullable=False)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    payment_mode: Mapped[Optional[PaymentMode]] = mapped_column(
        String(20), nullable=True
    )
    vendor_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    vendor_contact: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    receipt_doc: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    # ------------------------------------------------------------------ #
    # Approval workflow
    # ------------------------------------------------------------------ #
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    status: Mapped[ExpenseStatus] = mapped_column(
        String(20),
        nullable=False,
        default=ExpenseStatus.PENDING,
        index=True,
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    building: Mapped["Building"] = relationship("Building", lazy="joined")

    def __repr__(self) -> str:
        return f"<Expense id={self.id} title={self.title!r} amount={self.amount}>"
