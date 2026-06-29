"""Building Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class BuildingBase(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    address: str
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    pincode: str = Field(min_length=4, max_length=10)
    total_floors: Optional[int] = Field(default=None, ge=1)
    total_flats: Optional[int] = Field(default=None, ge=1)
    registration_no: Optional[str] = None
    year_built: Optional[int] = Field(default=None, ge=1800, le=2100)
    amenities: Optional[Dict[str, Any]] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None


class BuildingCreate(BuildingBase):
    pass


class BuildingUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    address: Optional[str] = None
    city: Optional[str] = Field(default=None, min_length=2, max_length=100)
    state: Optional[str] = None
    pincode: Optional[str] = None
    total_floors: Optional[int] = None
    total_flats: Optional[int] = None
    registration_no: Optional[str] = None
    year_built: Optional[int] = None
    amenities: Optional[Dict[str, Any]] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    is_active: Optional[bool] = None


class BuildingResponse(BuildingBase):
    id: UUID
    logo: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class BuildingWithStats(BuildingResponse):
    total_members: int = 0
    occupied_flats: int = 0
    vacant_flats: int = 0
    monthly_income: float = 0.0
    monthly_expenses: float = 0.0
