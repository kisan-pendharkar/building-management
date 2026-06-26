"""Custom exceptions and FastAPI exception handlers."""

from typing import Any, Dict, Optional

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


# ---------------------------------------------------------------------------
# Standard error response builder
# ---------------------------------------------------------------------------

def _error_response(
    status_code: int,
    detail: str,
    error_code: str,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    body: Dict[str, Any] = {
        "detail": detail,
        "error_code": error_code,
        "status_code": status_code,
    }
    if extra:
        body.update(extra)
    return body


# ---------------------------------------------------------------------------
# Custom exception hierarchy
# ---------------------------------------------------------------------------

class AppBaseException(Exception):
    """Root exception for all application-level errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_ERROR"

    def __init__(self, detail: str = "An unexpected error occurred.") -> None:
        self.detail = detail
        super().__init__(detail)


class NotFoundError(AppBaseException):
    """Resource does not exist."""

    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"

    def __init__(self, detail: str = "The requested resource was not found.") -> None:
        super().__init__(detail)


class UnauthorizedError(AppBaseException):
    """Authentication required or token invalid."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "UNAUTHORIZED"

    def __init__(self, detail: str = "Authentication credentials are missing or invalid.") -> None:
        super().__init__(detail)


class ForbiddenError(AppBaseException):
    """Authenticated user lacks permission."""

    status_code = status.HTTP_403_FORBIDDEN
    error_code = "FORBIDDEN"

    def __init__(self, detail: str = "You do not have permission to perform this action.") -> None:
        super().__init__(detail)


class ValidationError(AppBaseException):
    """Input data failed business-level validation."""

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "VALIDATION_ERROR"

    def __init__(self, detail: str = "The provided data is invalid.") -> None:
        super().__init__(detail)


class DuplicateError(AppBaseException):
    """A record with the same unique key already exists."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "DUPLICATE"

    def __init__(self, detail: str = "A resource with this identifier already exists.") -> None:
        super().__init__(detail)


class BusinessLogicError(AppBaseException):
    """General business rule violation."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "BUSINESS_LOGIC_ERROR"

    def __init__(self, detail: str = "This operation violates a business rule.") -> None:
        super().__init__(detail)


# ---------------------------------------------------------------------------
# Exception handlers
# ---------------------------------------------------------------------------

async def app_exception_handler(request: Request, exc: AppBaseException) -> JSONResponse:
    """Handle all custom application exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=_error_response(exc.status_code, exc.detail, exc.error_code),
    )


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Handle Starlette / FastAPI HTTPExceptions with a uniform envelope."""
    error_codes: Dict[int, str] = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        422: "UNPROCESSABLE_ENTITY",
        429: "RATE_LIMIT_EXCEEDED",
        500: "INTERNAL_ERROR",
    }
    error_code = error_codes.get(exc.status_code, "HTTP_ERROR")
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content=_error_response(exc.status_code, detail, error_code),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle pydantic request validation errors."""
    errors = exc.errors()
    detail = "; ".join(
        f"{' -> '.join(str(loc) for loc in e['loc'])}: {e['msg']}"
        for e in errors
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=_error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail,
            "VALIDATION_ERROR",
            {"errors": errors},
        ),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for any unhandled exception – never leak tracebacks."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "An internal server error occurred.",
            "INTERNAL_ERROR",
        ),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI application instance."""
    app.add_exception_handler(AppBaseException, app_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)  # type: ignore[arg-type]
