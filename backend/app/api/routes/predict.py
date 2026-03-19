"""Prediction endpoints — single and batch ingredient sensitivity prediction."""
import hashlib
import logging
from fastapi import APIRouter, HTTPException, Depends

from app.schemas import (
    PredictRequest, PredictResponse,
    BatchPredictRequest, BatchPredictResponse,
)
from app.ml.inference import ml_service
from app.core.cache import cache_get, cache_set

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/predict", tags=["Prediction"])


def _cache_key(name: str, data: dict) -> str:
    raw = f"{name}:{sorted(data.items())}"
    return "pred:" + hashlib.md5(raw.encode()).hexdigest()


@router.post("", response_model=PredictResponse, summary="Predict ingredient sensitivity")
async def predict_ingredient(request: PredictRequest):
    """
    Predict whether a makeup ingredient is likely to cause a sensitivity
    reaction in Black skin (Fitzpatrick IV-VI).

    - Returns **prediction**: `sensitive` or `safe`
    - Returns **risk_level**: `low | medium | high | critical`
    - Returns **risk_score**: 0–100
    - Returns **top_risk_factors**: human-readable explanations
    - Returns **black_skin_recommendation**: tailored advice
    """
    if not ml_service.is_loaded:
        raise HTTPException(status_code=503, detail="ML model is not ready")

    raw = request.model_dump()
    name = raw.pop("ingredient_name")
    cache_key = _cache_key(name, raw)

    # Check cache
    cached = await cache_get(cache_key)
    if cached:
        cached["from_cache"] = True
        return PredictResponse(**cached)

    try:
        result = ml_service.predict(name, raw)
    except Exception as exc:
        logger.error(f"Prediction error: {exc}")
        raise HTTPException(status_code=500, detail="Prediction failed")

    await cache_set(cache_key, result)
    result["from_cache"] = False
    return PredictResponse(**result)


@router.post(
    "/batch",
    response_model=BatchPredictResponse,
    summary="Batch predict a full ingredient list",
)
async def predict_batch(request: BatchPredictRequest):
    """
    Predict sensitivity for all ingredients in a product's ingredient list.
    Returns per-ingredient results + an overall product risk assessment.
    """
    if not ml_service.is_loaded:
        raise HTTPException(status_code=503, detail="ML model is not ready")

    results = []
    for ing in request.ingredients:
        raw = ing.model_dump()
        name = raw.pop("ingredient_name")
        try:
            res = ml_service.predict(name, raw)
            res["from_cache"] = False
            results.append(PredictResponse(**res))
        except Exception as exc:
            logger.warning(f"Skipping {name}: {exc}")

    sensitive = [r for r in results if r.prediction == "sensitive"]
    safe = [r for r in results if r.prediction == "safe"]
    total = len(results)

    pct_sensitive = len(sensitive) / total if total else 0
    if pct_sensitive >= 0.5:
        overall = "HIGH RISK — majority of ingredients are concerning for Black skin"
    elif pct_sensitive >= 0.25:
        overall = "MODERATE RISK — several ingredients need attention for Fitzpatrick IV-VI"
    elif pct_sensitive > 0:
        overall = "LOW-MODERATE RISK — a few ingredients may cause issues for darker skin tones"
    else:
        overall = "LOW RISK — this product appears safe for Black skin"

    return BatchPredictResponse(
        results=results,
        total_ingredients=total,
        sensitive_count=len(sensitive),
        safe_count=len(safe),
        overall_product_risk=overall,
    )
