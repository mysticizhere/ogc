from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.exceptions.base_exception import AppException
from app.initializers.listners import on_shutdown, on_startup
from app.routes import conformance, execution, jobs, landing, processes
from app.utils.common_utils import CONFIG

_rate_cfg = CONFIG.config.get("RATE_LIMIT") or {}
_default_limit = _rate_cfg.get("default", "100/minute") if _rate_cfg.get("enabled", True) else "2000/minute"
limiter = Limiter(key_func=get_remote_address, default_limits=[_default_limit])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB. Shutdown: dispose DB."""
    await on_startup()
    try:
        yield
    finally:
        await on_shutdown()


def create_application() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="OGC API - Processes",
        description="OGC API - Processes for processing geospatial information on the web.",
        version="1.0.0",
        lifespan=lifespan,
    )

    # CORS from config
    cors_cfg = CONFIG.config.get("CORS") or {}
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_cfg.get("origins", ["*"]),
        allow_credentials=cors_cfg.get("allow_credentials", False),
        allow_methods=cors_cfg.get("methods", ["GET", "POST", "DELETE", "OPTIONS"]),
        allow_headers=["*"],
    )

    # Rate limiting
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)

    app.include_router(landing.router)
    app.include_router(conformance.router)
    app.include_router(processes.router)
    app.include_router(jobs.router)
    app.include_router(execution.router)

    return app


app = create_application()


@app.exception_handler(AppException)
async def app_exception_handler(request, exc: AppException) -> JSONResponse:
    """Handle application AppException with proper status code and body."""
    content = {"error": exc.error}
    if exc.code is not None:
        content["code"] = exc.code
    if exc.meta is not None:
        content["meta"] = exc.meta
    return JSONResponse(status_code=exc.status_code, content=content)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
