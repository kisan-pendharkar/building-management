"""Custom Starlette middleware: audit logging and request timing."""

import time
import uuid
from typing import Optional

from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from app.config import settings
from app.constants.enums import AuditAction


def _extract_user_id_from_request(request: Request) -> Optional[uuid.UUID]:
    """Try to extract the user UUID from the Authorization header JWT.

    Returns None if missing, invalid, or any error occurs – never raises.
    """
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth.removeprefix("Bearer ").strip()
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
        sub = payload.get("sub")
        if sub:
            return uuid.UUID(sub)
    except (JWTError, ValueError, Exception):
        pass
    return None


def _method_to_action(method: str) -> AuditAction:
    """Map an HTTP method to an :class:`~app.constants.enums.AuditAction`."""
    mapping = {
        "POST": AuditAction.CREATE,
        "PUT": AuditAction.UPDATE,
        "PATCH": AuditAction.UPDATE,
        "DELETE": AuditAction.DELETE,
    }
    return mapping.get(method.upper(), AuditAction.CREATE)


def _path_to_resource_type(path: str) -> str:
    """Derive a human-readable resource type from a URL path.

    E.g.  '/api/v1/buildings/123/flats' -> 'flats'
    """
    parts = [p for p in path.split("/") if p and not _is_uuid(p)]
    return parts[-1] if parts else path


def _is_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# Audit log middleware
# ---------------------------------------------------------------------------

class AuditLogMiddleware(BaseHTTPMiddleware):
    """Create an :class:`~app.models.audit_log.AuditLog` record for every
    mutating HTTP request (POST / PUT / PATCH / DELETE).

    The record is written *after* the response is sent so it does not add
    latency to the user-facing call.
    """

    AUDITED_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        if request.method.upper() in self.AUDITED_METHODS:
            # Fire-and-forget (best-effort) – errors must not affect the response
            try:
                await self._write_audit_log(request, response.status_code)
            except Exception:
                pass  # Never let audit logging break the request/response cycle

        return response

    async def _write_audit_log(self, request: Request, status_code: int) -> None:
        """Persist one :class:`~app.models.audit_log.AuditLog` row."""
        from app.database import AsyncSessionLocal
        from app.models.audit_log import AuditLog

        user_id = _extract_user_id_from_request(request)
        action = _method_to_action(request.method)
        resource_type = _path_to_resource_type(request.url.path)

        # Try to extract resource_id from the last path segment
        path_parts = [p for p in request.url.path.split("/") if p]
        resource_id: Optional[uuid.UUID] = None
        if path_parts and _is_uuid(path_parts[-1]):
            resource_id = uuid.UUID(path_parts[-1])

        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("User-Agent")

        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            status=str(status_code),
        )

        async with AsyncSessionLocal() as session:
            session.add(log)
            await session.commit()


# ---------------------------------------------------------------------------
# Request logging middleware
# ---------------------------------------------------------------------------

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every incoming request with its method, path, and elapsed time."""

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)
        import logging

        self._logger = logging.getLogger("bms.access")

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000

        self._logger.info(
            "%s %s -> %d  (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        return response
