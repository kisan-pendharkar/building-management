"""Flat Pydantic schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import FlatStatus, FlatType


class MemberSummary(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    phone: Optional[str] = None
    flat_number: Optional[str] = None
    member_type: str

    model_config = {"from_attributes": True}


class FlatBase(BaseModel):
    flat_number: str = Field(min_length=1, max_length=20)
    floor: Optional[int] = None
    wing: Optional[str] = Field(default=None, max_length=10)
    flat_type: Optional[FlatType] = None
    area_sqft: Optional[float] = Field(default=None, gt=0)
    bedrooms: Optional[int] = Field(default=None, ge=0)
    bathrooms: Optional[int] = Field(default=None, ge=0)
    monthly_rent: Optional[float] = Field(default=None, ge=0)
    maintenance_charge: Optional[float] = Field(default=None, ge=0)
    is_for_rent: bool = False
    is_for_sale: bool = False
    notes: Optional[str] = None


class FlatCreate(FlatBase):
    building_id: UUID


class FlatUpdate(BaseModel):
    flat_number: Optional[str] = None
    floor: Optional[int] = None
    wing: Optional[str] = None
    flat_type: Optional[FlatType] = None
    area_sqft: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    monthly_rent: Optional[float] = None
    maintenance_charge: Optional[float] = None
    is_for_rent: Optional[bool] = None
    is_for_sale: Optional[bool] = None
    notes: Optional[str] = None


class FlatResponse(FlatBase):
    id: UUID
    building_id: UUID
    status: FlatStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class FlatWithMember(FlatResponse):
    current_member: Optional[MemberSummary] = None


class StatusUpdate(BaseModel):
    status: FlatStatus
