"""Visitor Pydantic schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class VisitorBase(BaseModel):
    building_id: UUID
    flat_id: Optional[UUID] = None
    visitor_name: str = Field(min_length=1, max_length=200)
    phone: Optional[str] = None
    purpose: Optional[str] = None
    vehicle_number: Optional[str] = None
    host_member_id: Optional[UUID] = None
    notes: Optional[str] = None


class VisitorCreate(VisitorBase):
    pass


class VisitorResponse(VisitorBase):
    id: UUID
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class CheckoutRequest(BaseModel):
    notes: Optional[str] = None
