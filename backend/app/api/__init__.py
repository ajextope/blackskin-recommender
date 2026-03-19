from fastapi import APIRouter
from app.api.routes.predict import router as predict_router
from app.api.routes.recommend import router as recommend_router
from app.api.routes.catalog import ingredients_router, products_router
from app.api.routes.health import router as health_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(predict_router)
api_router.include_router(recommend_router)
api_router.include_router(ingredients_router)
api_router.include_router(products_router)
api_router.include_router(health_router)
