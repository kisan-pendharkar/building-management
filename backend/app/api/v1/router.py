"""Aggregate all v1 routers under /api/v1."""

from fastapi import APIRouter

from app.api.v1 import (
    audit_logs,
    auth,
    buildings,
    complaints,
    dashboard,
    expenses,
    flats,
    income,
    maintenance,
    members,
    notifications,
    notices,
    parking,
    reports,
    staff,
    visitors,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(buildings.router)
api_router.include_router(flats.router)
api_router.include_router(members.router)
api_router.include_router(maintenance.router)
api_router.include_router(expenses.router)
api_router.include_router(income.router)
api_router.include_router(complaints.router)
api_router.include_router(notices.router)
api_router.include_router(staff.router)
api_router.include_router(visitors.router)
api_router.include_router(parking.router)
api_router.include_router(notifications.router)
api_router.include_router(dashboard.router)
api_router.include_router(reports.router)
api_router.include_router(audit_logs.router)
