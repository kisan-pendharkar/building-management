"""Dashboard Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_buildings: int = 0
    total_flats: int = 0
    total_members: int = 0
    occupied_flats: int = 0
    vacant_flats: int = 0
    pending_maintenance_count: int = 0
    pending_maintenance_amount: float = 0.0
    paid_maintenance_amount: float = 0.0
    monthly_income: float = 0.0
    monthly_expenses: float = 0.0
    current_balance: float = 0.0
    open_complaints: int = 0


class FinancialOverview(BaseModel):
    months: List[str] = []
    income: List[float] = []
    expenses: List[float] = []


class OccupancyData(BaseModel):
    building_name: str
    occupied: int
    vacant: int
    total: int


class RecentActivity(BaseModel):
    action: str
    resource_type: str
    resource_name: str
    user_name: str
    timestamp: datetime


class MaintenanceDues(BaseModel):
    overdue_count: int = 0
    overdue_amount: float = 0.0
    upcoming_count: int = 0
    upcoming_amount: float = 0.0
    records: List[Dict[str, Any]] = []
