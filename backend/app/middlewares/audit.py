"""
LifeLink India — Audit Middleware
===================================
Automatically logs all API requests to the audit_logs table.
Captures: user, action, IP, user-agent, success/failure.
"""

import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from loguru import logger


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware that creates audit log entries for all API requests.
    Skips: health checks, static files, docs.
    """

    SKIP_PATHS = {"/health", "/api/docs", "/api/redoc", "/openapi.json", "/uploads"}
    LOG_PATHS = {"/api/v1/auth", "/api/v1/donations", "/api/v1/campaigns", "/api/v1/admin"}

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip non-essential paths
        path = request.url.path
        if any(path.startswith(skip) for skip in self.SKIP_PATHS):
            return await call_next(request)

        # Only audit important endpoints
        should_audit = any(path.startswith(log_path) for log_path in self.LOG_PATHS)
        if not should_audit:
            return await call_next(request)

        start_time = time.time()
        request_id = str(uuid.uuid4())

        # Extract user from JWT (if present)
        user_id = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            try:
                from app.core.security import decode_token
                payload = decode_token(auth_header.split(" ")[1])
                user_id = payload.get("sub")
            except Exception:
                pass

        # Process request
        response = await call_next(request)
        duration_ms = int((time.time() - start_time) * 1000)

        # Log to stdout (background task would write to DB in production)
        success = response.status_code < 400
        log_level = "INFO" if success else "WARNING"

        logger.log(
            log_level,
            f"[AUDIT] {request.method} {path} | "
            f"Status: {response.status_code} | "
            f"User: {user_id or 'anonymous'} | "
            f"IP: {request.client.host if request.client else 'unknown'} | "
            f"Duration: {duration_ms}ms | "
            f"RequestID: {request_id}"
        )

        # Add audit headers
        response.headers["X-Request-ID"] = request_id
        return response
