"""Expense Pydantic schemas."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.constants.enums import ExpenseCategory, ExpenseStatus, PaymentMode


class ExpenseBase(BaseModel):
    building_id: UUID
    category: ExpenseCategory
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    amount: float = Field(gt=0)
    expense_date: date
    payment_mode: Optional[PaymentMode] = None
    vendor_name: Optional[str] = None
    vendor_contact: Optional[str] = None
    notes: Optional[str] = None


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    category: Optional[ExpenseCategory] = None
    title: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    expense_date: Optional[date] = None
    payment_mode: Optional[PaymentMode] = None
    vendor_name: Optional[str] = None
    vendor_contact: Optional[str] = None
    notes: Optional[str] = None


class ExpenseResponse(ExpenseBase):
    id: UUID
    status: ExpenseStatus
    receipt_doc: Optional[str] = None
    approved_by: Optional[UUID] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ExpenseSummary(BaseModel):
    total_amount: float = 0.0
    by_category: Dict[str, float] = {}
    monthly_trend: List[Dict[str, Any]] = []
