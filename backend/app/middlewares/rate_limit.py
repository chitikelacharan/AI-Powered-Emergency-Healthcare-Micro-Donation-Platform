"""
LifeLink India — Rate Limiter
================================
Request rate limiting using slowapi (Redis-backed).
Different limits for different endpoint categories.
"""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI


def setup_rate_limiter(app: FastAPI) -> Limiter:
    """Configure and attach rate limiter to the FastAPI app."""
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=["60/minute"],
        storage_uri="memory://",  # Use Redis URL in production
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    return limiter


# Shared limiter instance for use in routes
limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")
