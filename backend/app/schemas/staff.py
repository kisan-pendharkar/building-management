"""Staff Pydantic schemas."""

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import StaffRole


class StaffBase(BaseModel):
    building_id: UUID
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: Optional[str] = None
    phone: Optional[str] = None
    role: StaffRole
    department: Optional[str] = None
    salary: Optional[float] = None
    join_date: Optional[date] = None
    shift: Optional[str] = None


class StaffCreate(StaffBase):
    pass


class StaffUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[StaffRole] = None
    department: Optional[str] = None
    salary: Optional[float] = None
    join_date: Optional[date] = None
    shift: Optional[str] = None
    is_active: Optional[bool] = None


class StaffResponse(StaffBase):
    id: UUID
    employee_id: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
