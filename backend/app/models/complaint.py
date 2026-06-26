"""Complaint model – resident service / grievance ticket."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import ComplaintCategory, ComplaintPriority, ComplaintStatus
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.flat import Flat
    from app.models.member import Member
    from app.models.staff import Staff


class Complaint(BaseModel):
    """A service request / grievance raised by a resident."""

    __tablename__ = "complaints"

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
    member_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("members.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Ticket details
    # ------------------------------------------------------------------ #
    complaint_no: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, index=True
    )
    category: Mapped[ComplaintCategory] = mapped_column(
        String(50), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    priority: Mapped[ComplaintPriority] = mapped_column(
        String(20),
        nullable=False,
        default=ComplaintPriority.MEDIUM,
        index=True,
    )
    status: Mapped[ComplaintStatus] = mapped_column(
        String(20),
        nullable=False,
        default=ComplaintStatus.OPEN,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Assignment / resolution
    # ------------------------------------------------------------------ #
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("staff.id", ondelete="SET NULL"),
        nullable=True,
    )
    resolution_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    attachments: Mapped[Optional[List[Any]]] = mapped_column(
        JSONB, nullable=True, default=list
    )

    raised_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    resolved_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    building: Mapped["Building"] = relationship("Building", lazy="joined")
    flat: Mapped[Optional["Flat"]] = relationship("Flat", lazy="joined")
    member: Mapped[Optional["Member"]] = relationship("Member", lazy="joined")
    assigned_staff: Mapped[Optional["Staff"]] = relationship(
        "Staff", foreign_keys=[assigned_to], lazy="joined"
    )

    def __repr__(self) -> str:
        return (
            f"<Complaint id={self.id} no={self.complaint_no!r} status={self.status}>"
        )
