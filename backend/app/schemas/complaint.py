"""Complaint Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import ComplaintCategory, ComplaintPriority, ComplaintStatus


class ComplaintBase(BaseModel):
    building_id: UUID
    flat_id: Optional[UUID] = None
    category: ComplaintCategory
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    priority: ComplaintPriority = ComplaintPriority.MEDIUM


class ComplaintCreate(ComplaintBase):
    pass


class ComplaintUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[ComplaintPriority] = None
    category: Optional[ComplaintCategory] = None


class AssignRequest(BaseModel):
    staff_id: UUID


class StatusUpdateRequest(BaseModel):
    status: ComplaintStatus
    resolution_note: Optional[str] = None


class ComplaintResponse(BaseModel):
    id: UUID
    building_id: UUID
    flat_id: Optional[UUID] = None
    member_id: Optional[UUID] = None
    complaint_no: str
    category: ComplaintCategory
    title: str
    description: str
    priority: ComplaintPriority
    status: ComplaintStatus
    assigned_to: Optional[UUID] = None
    assigned_to_name: Optional[str] = None
    member_name: Optional[str] = None
    flat_number: Optional[str] = None
    resolution_note: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ComplaintStats(BaseModel):
    total: int = 0
    open: int = 0
    assigned: int = 0
    in_progress: int = 0
    resolved: int = 0
    closed: int = 0
    rejected: int = 0
    by_category: Dict[str, int] = {}
