"""FastAPI application entry point."""
import os
import secrets
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database.sqlite import init_schema
from logging_config.loguru_setup import setup_logging
from audit.jsonl_writer import log_system_event
from plugins.registry import plugin_registry

# Initialize logging first
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    # Startup
    logger.info("Starting ACTENT backend...")
    
    # Ensure data directories exist
    Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
    Path(settings.audit_dir).mkdir(parents=True, exist_ok=True)
    
    # Auto-generate JWT secret if not provided
    if not settings.jwt_secret:
        key = Path(settings.database_path).with_suffix(".jwt-key")
        if not key.exists():
            with os.fdopen(os.open(key, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
                f.write(secrets.token_hex(32))
        settings.jwt_secret = key.read_text().strip()
    if len(settings.jwt_secret.encode()) < 32:
        raise RuntimeError("JWT_SECRET requires at least 32 bytes")
    
    # Initialize database
    init_schema()
    logger.info("Database initialized")
    
    # Activate plugins
    await plugin_registry.activate_all(app)
    
    log_system_event("INFO", "Backend started")
    logger.info("ACTENT ready")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    await plugin_registry.deactivate_all(app)
    log_system_event("INFO", "Backend stopped")
    logger.info("Backend stopped")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="ACTENT API",
        version="0.1.0",
        lifespan=lifespan,
    )
    
    # CORS — same origin by default
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    from fastapi.exceptions import RequestValidationError
    from starlette.exceptions import HTTPException as HTTPError
    from fastapi.responses import JSONResponse
    from http import HTTPStatus

    @app.exception_handler(RequestValidationError)
    @app.exception_handler(HTTPError)
    async def problem(request, exc):
        status = getattr(exc,"status_code",422)
        title = HTTPStatus(status).phrase
        return JSONResponse({"type":"about:blank","title":title,"status":status,
            "detail":getattr(exc,"detail","请检查输入内容与取值范围"),
            "code":HTTPStatus(status).name,"request_id":secrets.token_hex(12)},
            status_code=status,headers=getattr(exc,"headers",None),media_type="application/problem+json")

    from routers.focus import router as focus_router
    app.include_router(focus_router)

    @app.middleware("http")
    async def private_responses(request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "private, no-store"
        return response

    # Auth router
    from routers.auth import router as auth_router
    app.include_router(auth_router)
    
    # Task router
    from routers.tasks import router as tasks_router
    app.include_router(tasks_router)
    from routers.planning import router as planning_router
    app.include_router(planning_router)
    from routers.bridge import router as bridge_router
    app.include_router(bridge_router)
    
    # Polish router
    from routers.polish import router as polish_router
    app.include_router(polish_router)

    # Config router
    from routers.config import router as config_router
    app.include_router(config_router)

    # Health check
    @app.get("/api/health")
    async def health_check():
        return {"status": "ok", "version": "0.1.0"}
    
    root = Path(__file__).resolve().parents[1]

    @app.get("/", include_in_schema=False)
    @app.get("/{asset}", include_in_schema=False)
    def frontend(asset: str = "index.html"):
        from fastapi import HTTPException
        if asset not in {"index.html", "app.js", "data.js", "styles.css", "favicon.ico"}:
            raise HTTPException(404)
        return FileResponse(root / asset, headers={
            "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' https://cdn.jsdelivr.net; frame-ancestors 'none'; base-uri 'none'",
            "Cache-Control": "no-store",
        })

    return app


# App instance for uvicorn
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
