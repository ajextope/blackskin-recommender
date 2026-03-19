"""Health check and application statistics endpoints."""
from fastapi import APIRouter
from app.core.config import settings
from app.ml.inference import ml_service
from app.ml.recommender import recommender
from app.api.routes.catalog import get_ingredients_df, get_products_df

router = APIRouter(tags=["System"])


@router.get("/health", summary="Health check")
async def health_check():
    df_ing = get_ingredients_df()
    df_prod = get_products_df()
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "ml_model": "loaded" if ml_service.is_loaded else "not_loaded",
        "recommender": "loaded" if recommender.is_loaded else "not_loaded",
        "ingredients_loaded": len(df_ing) if df_ing is not None else 0,
        "products_loaded": len(df_prod) if df_prod is not None else 0,
    }


@router.get("/stats", summary="Dataset and model statistics")
async def get_stats():
    df = get_ingredients_df()
    model_info = ml_service.model_info if ml_service.is_loaded else {}
    if df is not None:
        stats = {
            "total_ingredients": len(df),
            "sensitive_ingredients": int(df["sensitive_label"].sum()),
            "safe_ingredients": int((df["sensitive_label"] == 0).sum()),
            "categories": int(df["category"].nunique()),
            "avg_ewg_score": round(float(df["ewg_score"].mean()), 2),
        }
    else:
        stats = {}
    df_prod = get_products_df()
    return {
        "dataset": stats,
        "products": {"total": len(df_prod) if df_prod is not None else 0},
        "model": model_info,
    }
