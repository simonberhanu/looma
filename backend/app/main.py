from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.api.routes import auth, logs, views
from app.core.config import get_settings
from app.core.db import SessionLocal


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Looma API", version="0.1.0", docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")

    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    api = APIRouter(prefix="/api/v1")
    for module in (auth, logs, views):
        api.include_router(module.router)
    app.include_router(api)

    @app.get("/api/health", tags=["health"])
    async def health() -> dict[str, str]:
        """Liveness only: doesn't touch the database, so frequent checks let Neon scale to zero."""
        return {"status": "ok"}

    @app.get("/api/health/db", tags=["health"])
    async def health_db() -> dict[str, str]:
        async with SessionLocal() as session:
            await session.execute(text("select 1"))
        return {"status": "ok", "database": "ok"}

    if settings.frontend_dist:
        _mount_spa(app, Path(settings.frontend_dist).resolve())
    return app


def _mount_spa(app: FastAPI, dist: Path) -> None:
    """Serve the built Vue app from the same origin as the API (one deploy, simple cookies)."""
    if not (dist / "index.html").is_file():
        return
    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        if path.startswith("api/"):
            raise HTTPException(404, "Not found")
        candidate = (dist / path).resolve()
        if path and candidate.is_file() and dist in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(dist / "index.html")


app = create_app()
