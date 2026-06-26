"""Member Pydantic schemas."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.constants.enums import MemberType


class MemberBase(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=20)
    alternate_phone: Optional[str] = Field(default=None, max_length=20)
    member_type: MemberType = MemberType.OWNER
    move_in_date: Optional[date] = None
    id_proof_type: Optional[str] = None
    id_proof_number: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    vehicle_numbers: Optional[List[str]] = None


class MemberCreate(MemberBase):
    flat_id: UUID
    building_id: UUID


class MemberUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    alternate_phone: Optional[str] = None
    member_type: Optional[MemberType] = None
    move_in_date: Optional[date] = None
    id_proof_type: Optional[str] = None
    id_proof_number: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    vehicle_numbers: Optional[List[str]] = None


class MemberResponse(MemberBase):
    id: UUID
    flat_id: UUID
    building_id: UUID
    flat_number: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class MemberSummary(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    phone: Optional[str] = None
    flat_number: Optional[str] = None
    member_type: str

    model_config = {"from_attributes": True}
