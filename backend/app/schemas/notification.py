"""Notification Pydantic schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel

from app.constants.enums import NotificationType


class NotificationResponse(BaseModel):
    id: UUID
    type: NotificationType
    title: str
    message: str
    is_read: bool
    read_at: Optional[datetime] = None
    ref_type: Optional[str] = None
    ref_id: Optional[UUID] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class BroadcastRequest(BaseModel):
    building_id: UUID
    title: str
    message: str
    type: NotificationType = NotificationType.EMERGENCY
    user_ids: Optional[List[UUID]] = None  # None means all building members
