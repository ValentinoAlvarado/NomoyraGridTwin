from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core import get_db
from app.registry import router as registry_router


def create_app() -> FastAPI:
    api = FastAPI(
        title="Nomoyra Grid Twin Platform API",
        version="0.1.0",
        description="Tenant-scoped registries for sites, assets, devices and semantic signals.",
    )
    api.include_router(registry_router, prefix="/v1", tags=["Registry"])

    @api.get("/health/live", tags=["Health"])
    def live():
        return {"status": "alive"}

    @api.get("/health/ready", tags=["Health"])
    def ready(session: Session = Depends(get_db)):
        session.execute(text("SELECT 1"))
        return {"status": "ready", "database": "reachable"}

    return api


app = create_app()
