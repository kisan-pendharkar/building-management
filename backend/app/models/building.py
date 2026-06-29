"""Building model – top-level entity representing a residential complex."""

import uuid
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.flat import Flat
    from app.models.member import Member
    from app.models.user import User


class Building(BaseModel):
    """A residential society / apartment complex managed in the system."""

    __tablename__ = "buildings"

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    pincode: Mapped[str] = mapped_column(String(10), nullable=False)

    total_floors: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    total_flats: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    registration_no: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True, unique=True
    )
    year_built: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    amenities: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        default=dict,
        comment="JSON list / dict of available amenities",
    )

    contact_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    logo: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    flats: Mapped[List["Flat"]] = relationship(
        "Flat", back_populates="building", lazy="select", cascade="all, delete-orphan"
    )
    members: Mapped[List["Member"]] = relationship(
        "Member", back_populates="building", lazy="select"
    )
    users: Mapped[List["User"]] = relationship(
        "User",
        foreign_keys="User.building_id",
        back_populates="building",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Building id={self.id} name={self.name!r}>"
