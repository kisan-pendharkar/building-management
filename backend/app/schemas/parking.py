"""Parking Pydantic schemas."""

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import SlotType


class ParkingSlotBase(BaseModel):
    building_id: UUID
    slot_number: str = Field(min_length=1, max_length=20)
    slot_type: SlotType = SlotType.FOUR_WHEELER
    floor_level: Optional[str] = None
    monthly_charge: Optional[float] = Field(default=None, ge=0)
    notes: Optional[str] = None


class ParkingSlotCreate(ParkingSlotBase):
    pass


class ParkingSlotUpdate(BaseModel):
    slot_number: Optional[str] = None
    slot_type: Optional[SlotType] = None
    floor_level: Optional[str] = None
    monthly_charge: Optional[float] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class ParkingSlotResponse(ParkingSlotBase):
    id: UUID
    is_occupied: bool
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AllocationCreate(BaseModel):
    slot_id: UUID
    flat_id: UUID
    member_id: Optional[UUID] = None
    vehicle_number: Optional[str] = None
    vehicle_type: Optional[str] = None
    start_date: date


class AllocationResponse(BaseModel):
    id: UUID
    slot_id: UUID
    flat_id: UUID
    member_id: Optional[UUID] = None
    vehicle_number: Optional[str] = None
    vehicle_type: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    is_active: bool
    slot_number: Optional[str] = None
    flat_number: Optional[str] = None
    member_name: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
