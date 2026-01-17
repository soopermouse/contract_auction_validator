from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import logging

from app.api.endpoints import contracts, analysis, companies, auth, export, notifications
from app.database import engine
from app.models import contract, offer, user, notification
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

contract.Base.metadata.create_all(bind=engine)
offer.Base.metadata.create_all(bind=engine)
user.Base.metadata.create_all(bind=engine)
notification.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Contract Auction Validation System",
    description="AI-powered system for validating and comparing contract offers",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    logger.info(f"Serving static files from {static_dir}")

app.include_router(contracts.router, prefix="/api/v1/contracts", tags=["contracts"])
app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["analysis"])
app.include_router(companies.router, prefix="/api/v1/companies", tags=["companies"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(export.router, prefix="/api/v1/export", tags=["export"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "contract-auction"}


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    if full_path.startswith("api") or full_path.startswith("docs") or full_path.startswith("redoc"):
        return

    index_path = static_dir / "index.html"
    if index_path.exists():
        return FileResponse(index_path)

    return {"message": "Frontend not found"}


@app.get("/")
async def root():
    index_path = static_dir / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Contract Auction Validation System"}