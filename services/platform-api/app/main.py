from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from urllib.parse import urlsplit

from app.core import get_db, get_settings
from app.registry import router as registry_router


def resolve_cors_origins(app_env: str, configured_csv: str) -> list[str]:
    configured = [origin.strip() for origin in configured_csv.split(",") if origin.strip()]
    if "*" in configured:
        raise ValueError("CORS_ALLOWED_ORIGINS must be an explicit origin allowlist; wildcard is forbidden")

    origins: list[str] = []
    for origin in configured:
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError(f"Invalid CORS origin: {origin}")
        normalized = f"{parsed.scheme}://{parsed.netloc}"
        if normalized not in origins:
            origins.append(normalized)

    if app_env == "development":
        origins = list(dict.fromkeys([
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            *origins,
        ]))
    return origins


def create_app() -> FastAPI:
    api = FastAPI(
        title="Nomoyra Grid Twin Platform API",
        version="0.1.0",
        description="Tenant-scoped registries for sites, assets, devices and semantic signals.",
    )
    api.include_router(registry_router, prefix="/v1", tags=["Registry"])

    settings = get_settings()
    configured_origins = resolve_cors_origins(
        settings.app_env,
        settings.cors_allowed_origins,
    )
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
