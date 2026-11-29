from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core import get_db, get_settings
from app.registry import router as registry_router


def create_app() -> FastAPI:
    api = FastAPI(
        title="Nomoyra Grid Twin Platform API",
        version="0.1.0",
        description="Tenant-scoped registries for sites, assets, devices and semantic signals.",
    )
    api.include_router(registry_router, prefix="/v1", tags=["Registry"])

    settings = get_settings()
    configured_origins = [
        origin.strip()
        for origin in settings.cors_allowed_origins.split(",")
        if origin.strip()
    ]
    if settings.app_env == "development":
        configured_origins = list(dict.fromkeys([
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            *configured_origins,
        ]))
    if configured_origins:
        api.add_middleware(
            CORSMiddleware,
            allow_origins=configured_origins,
            allow_credentials=False,
            allow_methods=["GET", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type"],
            max_age=600,
        )

    @api.get("/health/live", tags=["Health"])
    def live():
        return {"status": "alive"}

    @api.get("/health/ready", tags=["Health"])
    def ready(session: Session = Depends(get_db)):
        try:
            session.execute(text("SELECT 1"))
        except SQLAlchemyError as exc:
            raise HTTPException(
                status_code=503,
                detail="Database unavailable",
            ) from exc
        return {"status": "ready", "database": "reachable"}

    return api


app = create_app()
