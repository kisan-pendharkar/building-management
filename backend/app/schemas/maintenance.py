"""Maintenance Pydantic schemas."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import MaintenanceStatus, PaymentMode


class MaintenanceRecordBase(BaseModel):
    flat_id: UUID
    building_id: UUID
    member_id: Optional[UUID] = None
    maintenance_type: str = "Monthly Maintenance"
    amount: float = Field(gt=0)
    gst_amount: float = Field(default=0.0, ge=0)
    penalty_amount: float = Field(default=0.0, ge=0)
    due_date: date
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2000, le=2100)
    notes: Optional[str] = None


class MaintenanceCreate(MaintenanceRecordBase):
    pass


class BulkGenerateRequest(BaseModel):
    building_id: UUID
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2000, le=2100)
    due_day: int = Field(default=10, ge=1, le=28)
    base_amount: float = Field(gt=0)


class PaymentRequest(BaseModel):
    payment_mode: PaymentMode
    transaction_ref: Optional[str] = None
    paid_date: date
    notes: Optional[str] = None


class MaintenanceResponse(BaseModel):
    id: UUID
    flat_id: UUID
    building_id: UUID
    member_id: Optional[UUID] = None
    maintenance_type: str
    amount: float
    gst_amount: float
    penalty_amount: float
    total_amount: float
    status: MaintenanceStatus
    due_date: date
    paid_date: Optional[date] = None
    payment_mode: Optional[str] = None
    transaction_ref: Optional[str] = None
    receipt_no: Optional[str] = None
    month: int
    year: int
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MaintenanceSummary(BaseModel):
    total: int = 0
    paid: int = 0
    pending: int = 0
    overdue: int = 0
    partial: int = 0
    waived: int = 0
    total_amount: float = 0.0
    paid_amount: float = 0.0
    pending_amount: float = 0.0
