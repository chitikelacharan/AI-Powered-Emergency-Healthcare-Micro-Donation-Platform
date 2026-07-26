"""
LifeLink India — FastAPI Application Entry Point
=================================================
Clean Architecture: Main app factory with all middleware,
routers, and startup/shutdown lifecycle hooks.
"""

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from loguru import logger

from app.core.config import settings
from app.core.database import engine, Base
from app.core.redis_client import redis_client
from app.api.v1.routers import (
    auth,
    users,
    patients,
    hospitals,
    government,
    admin,
    donations,
    campaigns,
    ai_services,
    notifications,
    analytics,
)
from app.websockets.manager import websocket_router
from app.middlewares.audit import AuditMiddleware
from app.middlewares.rate_limit import setup_rate_limiter


# ─── Lifespan (startup/shutdown) ──────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    # STARTUP
    logger.info("🚀 LifeLink India API starting up...")

    # Connect Redis
    await redis_client.connect()
    logger.info("✅ Redis connected")

    # Create DB tables (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database tables verified")

    logger.info("🌟 LifeLink India API is ready!")
    yield

    # SHUTDOWN
    logger.info("🛑 LifeLink India API shutting down...")
    await redis_client.disconnect()
    await engine.dispose()
    logger.info("✅ Cleanup complete")


# ─── Application Factory ──────────────────────────────────
def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="LifeLink India API",
        description="""
        ## AI-Powered Emergency Healthcare Micro Donation Platform

        LifeLink India is an educational prototype demonstrating how
        emergency healthcare micro-donations could work at national scale.

        ### Key Features
        - 🤖 **AI Medical Verification** — Gemini-powered report analysis
        - 🛡️ **Fraud Detection** — Multi-layer AI fraud prevention
        - 💊 **Emergency Priority** — Intelligent case prioritization
        - 💸 **Micro Donations** — ₹1 to any amount, UPI simulation
        - 📊 **Real-time Analytics** — Live donation tracking
        - 🔔 **WebSocket Notifications** — Real-time updates

        > ⚠️ **Educational Prototype Only** — Not affiliated with Government of India
        """,
        version="1.0.0",
        docs_url=None,  # Custom Swagger UI
        redoc_url="/api/redoc",
        lifespan=lifespan,
        swagger_ui_parameters={"persistAuthorization": True},
    )

    # ─── Middleware Stack ────────────────────────────────
    # GZip compression for responses
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Audit logging middleware
    app.add_middleware(AuditMiddleware)

    # Rate limiting
    setup_rate_limiter(app)

    # ─── Request timing middleware ───────────────────────
    @app.middleware("http")
    async def add_process_time_header(request: Request, call_next):
        start_time = time.time()
        response: Response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(round(process_time * 1000, 2))
        response.headers["X-API-Version"] = "1.0.0"
        return response

    # ─── Static Files ─────────────────────────────────────
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

    # ─── API Routers ──────────────────────────────────────
    api_prefix = "/api/v1"

    app.include_router(auth.router, prefix=f"{api_prefix}/auth", tags=["🔐 Authentication"])
    app.include_router(users.router, prefix=f"{api_prefix}/users", tags=["👤 Users"])
    app.include_router(patients.router, prefix=f"{api_prefix}/patients", tags=["🏥 Patients"])
    app.include_router(hospitals.router, prefix=f"{api_prefix}/hospitals", tags=["🏨 Hospitals"])
    app.include_router(government.router, prefix=f"{api_prefix}/government", tags=["🏛️ Government"])
    app.include_router(admin.router, prefix=f"{api_prefix}/admin", tags=["⚙️ Admin"])
    app.include_router(donations.router, prefix=f"{api_prefix}/donations", tags=["💸 Donations"])
    app.include_router(campaigns.router, prefix=f"{api_prefix}/campaigns", tags=["📢 Campaigns"])
    app.include_router(ai_services.router, prefix=f"{api_prefix}/ai", tags=["🤖 AI Services"])
    app.include_router(notifications.router, prefix=f"{api_prefix}/notifications", tags=["🔔 Notifications"])
    app.include_router(analytics.router, prefix=f"{api_prefix}/analytics", tags=["📊 Analytics"])

    # ─── WebSocket Router ─────────────────────────────────
    app.include_router(websocket_router, tags=["🔌 WebSockets"])

    # ─── Health Check Endpoint ────────────────────────────
    @app.get("/health", tags=["🩺 Health"])
    async def health_check():
        """System health check endpoint."""
        try:
            redis_ok = await redis_client.ping()
        except Exception:
            redis_ok = False

        return {
            "status": "healthy",
            "version": "1.0.0",
            "service": "LifeLink India API",
            "redis": "connected" if redis_ok else "disconnected",
        }

    # ─── Custom Swagger UI ────────────────────────────────
    @app.get("/api/docs", include_in_schema=False)
    async def custom_swagger_ui():
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title="LifeLink India — API Documentation",
            swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
        )

    return app


app = create_app()
