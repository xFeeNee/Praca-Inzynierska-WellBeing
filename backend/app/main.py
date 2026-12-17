from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.api.routers.entries import router as entries_router
from app.api.routers.health import router as health_router
from app.core.abuse import AbuseLimiter, RequestBodyLimitMiddleware
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title="Mental Wellbeing API",
        version="0.1.0",
        docs_url=None if settings.environment == "production" else "/docs",
        redoc_url=None if settings.environment == "production" else "/redoc",
        openapi_url=None if settings.environment == "production" else "/openapi.json",
    )
    app.state.abuse_limiter = AbuseLimiter(
        requests_per_minute=settings.requests_per_minute,
        max_concurrent=settings.max_concurrent_analyses,
    )
    app.add_middleware(RequestBodyLimitMiddleware, max_bytes=settings.max_request_bytes)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(entries_router)

    # Serve static web build (SPA + assets)
    # html=True serves index.html at directory URLs; unknown paths remain 404.
    # API routers are matched before mount, so /api/analyze stays reachable.
    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

    return app


app = create_app()
