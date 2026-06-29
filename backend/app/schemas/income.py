"""Income Pydantic schemas."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import IncomeSource, PaymentMode


class IncomeBase(BaseModel):
    building_id: UUID
    source: IncomeSource
    title: str = Field(min_length=1, max_length=255)
    amount: float = Field(gt=0)
    income_date: date
    payment_mode: Optional[PaymentMode] = None
    transaction_ref: Optional[str] = None
    payer_name: Optional[str] = None
    flat_id: Optional[UUID] = None
    notes: Optional[str] = None


class IncomeCreate(IncomeBase):
    pass


class IncomeUpdate(BaseModel):
    source: Optional[IncomeSource] = None
    title: Optional[str] = None
    amount: Optional[float] = None
    income_date: Optional[date] = None
    payment_mode: Optional[PaymentMode] = None
    transaction_ref: Optional[str] = None
    payer_name: Optional[str] = None
    flat_id: Optional[UUID] = None
    notes: Optional[str] = None


class IncomeResponse(IncomeBase):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


class IncomeSummary(BaseModel):
    total_amount: float = 0.0
    by_source: Dict[str, float] = {}
    monthly_trend: List[Dict[str, Any]] = []
