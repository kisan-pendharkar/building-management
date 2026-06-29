"""Member model – a resident or co-owner linked to a flat."""

import uuid
from datetime import date
from typing import TYPE_CHECKING, Any, Dict, Optional

from sqlalchemy import Boolean, Date, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import MemberType
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.flat import Flat
    from app.models.user import User


class Member(BaseModel):
    """A person who lives in or owns a flat – may or may not have a User account."""

    __tablename__ = "members"

    # ------------------------------------------------------------------ #
    # Foreign keys
    # ------------------------------------------------------------------ #
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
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

    # ------------------------------------------------------------------ #
    # Personal details
    # ------------------------------------------------------------------ #
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    alternate_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # ------------------------------------------------------------------ #
    # Membership details
    # ------------------------------------------------------------------ #
    member_type: Mapped[MemberType] = mapped_column(
        String(20),
        nullable=False,
        default=MemberType.OWNER,
    )
    move_in_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    move_out_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # ------------------------------------------------------------------ #
    # Identity / KYC
    # ------------------------------------------------------------------ #
    id_proof_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    id_proof_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    id_proof_doc: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    # ------------------------------------------------------------------ #
    # Emergency contact
    # ------------------------------------------------------------------ #
    emergency_contact_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    emergency_contact_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # ------------------------------------------------------------------ #
    # Extra
    # ------------------------------------------------------------------ #
    vehicle_numbers: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        default=list,
        comment="List of vehicle registration numbers",
    )
    profile_photo: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    user: Mapped[Optional["User"]] = relationship(
        "User", back_populates="members", lazy="joined"
    )
    flat: Mapped["Flat"] = relationship("Flat", back_populates="members", lazy="joined")
    building: Mapped["Building"] = relationship(
        "Building", back_populates="members", lazy="joined"
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:
        return f"<Member id={self.id} name={self.full_name!r} flat_id={self.flat_id}>"
