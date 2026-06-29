"""Notice Pydantic schemas."""

from datetime import datetime
from typing import Any, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import NoticeAudience, NoticeCategory


class NoticeBase(BaseModel):
    building_id: UUID
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    category: NoticeCategory = NoticeCategory.GENERAL
    publish_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    target_audience: NoticeAudience = NoticeAudience.ALL
    attachments: Optional[List[Any]] = None


class NoticeCreate(NoticeBase):
    pass


class NoticeUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[NoticeCategory] = None
    publish_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    target_audience: Optional[NoticeAudience] = None
    attachments: Optional[List[Any]] = None


class NoticeResponse(NoticeBase):
    id: UUID
    is_published: bool
    created_at: datetime

    model_config = {"from_attributes": True}
