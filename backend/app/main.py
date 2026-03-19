"""
BlackSkin ML System — FastAPI Application
==========================================
Main application factory with lifespan management,
CORS, middleware, and router registration.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.ml.inference import ml_service
from app.ml.recommender import recommender
from app.api.routes.catalog import _load_data as load_catalog_data
from app.api import api_router

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML models and data on startup, cleanup on shutdown."""
    logger.info("🚀 Starting BlackSkin ML System...")

    # Load ML model
    models_dir = Path(settings.MODELS_DIR)
    if (models_dir / "best_model.pkl").exists():
        ml_service.load(str(models_dir))
        logger.info("✓ ML inference service ready")
    else:
        logger.warning(f"⚠ Model not found at {models_dir}. Run train_model.py first.")

    # Load recommender
    data_dir = Path(settings.DATA_DIR)
    products_csv = data_dir / "products_catalog.csv"
    if products_csv.exists():
        recommender.load(str(products_csv))
        logger.info("✓ Recommender engine ready")
    else:
        logger.warning(f"⚠ Products catalog not found at {products_csv}")

    # Load catalog data into memory
    load_catalog_data()
    logger.info("✓ Catalog data loaded")

    logger.info(f"✓ {settings.APP_NAME} v{settings.APP_VERSION} ready — env: {settings.ENVIRONMENT}")
    yield

    # Shutdown
    from app.core.cache import close_redis
    await close_redis()
    logger.info("👋 Shutdown complete")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Machine learning system for predicting Black skin sensitivity to makeup "
            "ingredients and recommending safer alternatives (Fitzpatrick IV-VI focus)."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # Routers
    app.include_router(api_router)

    @app.get("/", tags=["Root"])
    async def root():
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "docs": "/docs",
            "health": "/api/v1/health",
        }

    return app


app = create_app()
