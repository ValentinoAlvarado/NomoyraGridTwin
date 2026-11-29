from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from collections.abc import Generator
from typing import Literal
from uuid import UUID

import json
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jsonschema import Draft202012Validator, FormatChecker
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="services/platform-api/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    app_env: Literal["development", "test", "staging", "production"] = "development"
    database_url: str
    migration_database_url: str | None = None
    jwt_public_key_file: Path | None = None
    jwt_issuer: str | None = None
    jwt_audience: str | None = None
    cors_allowed_origins: str = ""

    def public_key(self) -> str:
        if self.jwt_public_key_file is None:
            raise RuntimeError("JWT_PUBLIC_KEY_FILE is not configured")
        try:
            return self.jwt_public_key_file.read_text(encoding="utf-8")
        except OSError as exc:
            raise RuntimeError("JWT public key file cannot be read") from exc


@lru_cache
def get_settings() -> Settings:
    return Settings()


class Base(DeclarativeBase):
    pass


@event.listens_for(Session, "after_begin")
def _apply_postgres_tenant_context(session: Session, transaction, connection) -> None:
    """Apply tenant scope to each PostgreSQL transaction from the verified principal."""
    tenant_id = session.info.get("nomoyra_tenant_id")
    if tenant_id is None or connection.dialect.name != "postgresql":
        return
    connection.execute(
        text("SELECT set_config('nomoyra.tenant_id', :tenant_id, true)"),
        {"tenant_id": str(tenant_id)},
    )


@lru_cache
def get_engine():
    url = get_settings().database_url
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, pool_pre_ping=True, connect_args=connect_args)


@lru_cache
def get_session_factory():
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False, class_=Session)


def get_db() -> Generator[Session, None, None]:
    with get_session_factory()() as session:
        yield session


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: UUID
    roles: frozenset[str]
    site_ids: frozenset[str]


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Principal:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    settings = get_settings()
    try:
        public_key = settings.public_key()
        if not settings.jwt_issuer or not settings.jwt_audience:
            raise RuntimeError("JWT issuer/audience is not configured")
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail="Identity provider verification is not configured") from exc
    try:
        claims = jwt.decode(
            credentials.credentials,
            public_key,
            algorithms=["RS256"],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={"require": ["exp", "iat", "iss", "aud", "sub"]},
        )
        tenant_id = UUID(str(claims["tenant_id"]))
        roles = claims.get("roles", [])
        sites = claims.get("site_ids", [])
        if not isinstance(roles, list) or not all(isinstance(x, str) for x in roles):
            raise ValueError("invalid roles claim")
        if not isinstance(sites, list) or not all(isinstance(x, str) for x in sites):
            raise ValueError("invalid site_ids claim")
        if any(site != "*" and str(UUID(site)) != site.lower() for site in sites):
            raise ValueError("site_ids must contain UUIDs or '*'")
        if "*" in sites and not set(roles).intersection({"platform_admin", "tenant_admin"}):
            raise ValueError("wildcard site access requires an administrative role")
        return Principal(str(claims["sub"]), tenant_id, frozenset(roles), frozenset(sites))
    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def get_tenant_db(
    session: Session = Depends(get_db),
    principal: Principal = Depends(get_current_principal),
) -> Generator[Session, None, None]:
    """Yield a session scoped to the JWT tenant; scope is reapplied per transaction."""
    session.info["nomoyra_tenant_id"] = str(principal.tenant_id)
    try:
        yield session
    finally:
        session.info.pop("nomoyra_tenant_id", None)

def require_roles(*allowed: str):
    def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if "platform_admin" in principal.roles or principal.roles.intersection(allowed):
            return principal
        raise HTTPException(status_code=403, detail="Insufficient role for this operation")
    return dependency


def assert_site_access(principal: Principal, site_id: UUID) -> None:
    if principal.roles.intersection({"platform_admin", "tenant_admin"}):
        return
    if str(site_id) not in principal.site_ids and "*" not in principal.site_ids:
        raise HTTPException(status_code=403, detail="Site access denied")


@lru_cache
def _contract_schema() -> dict:
    relative = Path("packages/contracts/schemas/nomoyra-contracts.schema.json")
    for parent in Path(__file__).resolve().parents:
        path = parent / relative
        if path.is_file():
            document = json.loads(path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(document)
            return document
    raise RuntimeError("Canonical Nomoyra contracts were not found")


def validate_contract(definition: str, payload: dict) -> None:
    document = _contract_schema()
    if definition not in document["$defs"]:
        raise RuntimeError(f"Unknown canonical contract definition: {definition}")
    wrapper = {
        "$schema": document["$schema"],
        "$defs": document["$defs"],
        "$ref": f"#/$defs/{definition}",
    }
    errors = sorted(
        Draft202012Validator(wrapper, format_checker=FormatChecker()).iter_errors(payload),
        key=lambda e: list(e.path),
    )
    if errors:
        message = "; ".join(
            f"{'.'.join(str(p) for p in error.path) or '<root>'}: {error.message}"
            for error in errors
        )
        raise HTTPException(status_code=422, detail=f"Canonical {definition} contract rejected record: {message}")
