"""FastAPI application factory and entry-point."""

import logging
import logging.config
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.middleware import AuditLogMiddleware, RequestLoggingMiddleware

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("bms")


# ---------------------------------------------------------------------------
# Lifespan (startup / shutdown)
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Handle application startup and shutdown events."""
    # ---- startup ----
    logger.info("Starting %s v%s [%s]", settings.app_name, settings.version, settings.environment)
    try:
        from app.database import engine
        from sqlalchemy import text

        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Database connection verified.")
    except Exception as exc:
        logger.error("Database connection failed: %s", exc)

    yield

    # ---- shutdown ----
    logger.info("Shutting down %s.", settings.app_name)
    from app.database import close_db

    await close_db()


# ---------------------------------------------------------------------------
# Application instance
# ---------------------------------------------------------------------------

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.version,
        description=settings.description,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ------------------------------------------------------------------ #
    # Middleware (order matters – outermost registered first)
    # ------------------------------------------------------------------ #
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(AuditLogMiddleware)

    # ------------------------------------------------------------------ #
    # Exception handlers
    # ------------------------------------------------------------------ #
    register_exception_handlers(app)

    # ------------------------------------------------------------------ #
    # Routers
    # ------------------------------------------------------------------ #
    _register_routers(app)

    return app


def _register_routers(app: FastAPI) -> None:
    """Include all API v1 routers."""
    # Import here so that missing optional routers do not crash startup
    try:
        from app.api.v1.router import api_router

        app.include_router(api_router, prefix="/api/v1")
    except ImportError:
        logger.warning(
            "API v1 router not found – skipping. "
            "Create app/api/v1/router.py to register endpoints."
        )


# ---------------------------------------------------------------------------
# Root / health check
# ---------------------------------------------------------------------------

app = create_app()


@app.get("/", tags=["Health"], summary="Root health check")
async def root() -> JSONResponse:
    """Return a simple liveness probe response."""
    return JSONResponse(
        content={
            "status": "ok",
            "app": settings.app_name,
            "version": settings.version,
            "environment": settings.environment,
        }
    )


@app.get("/health", tags=["Health"], summary="Detailed health check")
async def health_check() -> JSONResponse:
    """Check database connectivity and return overall service health."""
    db_ok = False
    try:
        from app.database import engine
        from sqlalchemy import text

        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        pass

    overall = "healthy" if db_ok else "degraded"
    return JSONResponse(
        content={
            "status": overall,
            "database": "connected" if db_ok else "unreachable",
        },
        status_code=200 if db_ok else 503,
    )
