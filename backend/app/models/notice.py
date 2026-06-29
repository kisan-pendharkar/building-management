"""Notice model – society announcement / notice board entry."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any, List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import NoticeAudience, NoticeCategory
from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building


class Notice(BaseModel):
    """A notice or announcement published to building residents."""

    __tablename__ = "notices"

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
    # Content
    # ------------------------------------------------------------------ #
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[NoticeCategory] = mapped_column(
        String(50),
        nullable=False,
        default=NoticeCategory.GENERAL,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Publication settings
    # ------------------------------------------------------------------ #
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    publish_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expiry_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    attachments: Mapped[Optional[List[Any]]] = mapped_column(
        JSONB, nullable=True, default=list
    )
    target_audience: Mapped[NoticeAudience] = mapped_column(
        String(20),
        nullable=False,
        default=NoticeAudience.ALL,
    )

    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # ------------------------------------------------------------------ #
    # Relationships
    # ------------------------------------------------------------------ #
    building: Mapped["Building"] = relationship("Building", lazy="joined")

    def __repr__(self) -> str:
        return f"<Notice id={self.id} title={self.title!r} published={self.is_published}>"
