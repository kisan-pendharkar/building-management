"""Notification model – in-app / push alerts for users."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums import NotificationChannel, NotificationType
from app.models.base import BaseModel


class Notification(BaseModel):
    """A notification sent to a specific user."""

    __tablename__ = "notifications"

    # ------------------------------------------------------------------ #
    # Foreign keys
    # ------------------------------------------------------------------ #
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    building_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # ------------------------------------------------------------------ #
    # Notification details
    # ------------------------------------------------------------------ #
    type: Mapped[NotificationType] = mapped_column(
        String(50), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Generic reference to the related object (e.g. maintenance_record, complaint)
    ref_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    ref_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    channel: Mapped[NotificationChannel] = mapped_column(
        String(20),
        nullable=False,
        default=NotificationChannel.IN_APP,
    )

    def mark_read(self) -> None:
        """Mark this notification as read."""
        from datetime import timezone

        self.is_read = True
        self.read_at = datetime.now(timezone.utc)

    def __repr__(self) -> str:
        return (
            f"<Notification id={self.id} user_id={self.user_id} "
            f"type={self.type} read={self.is_read}>"
        )
