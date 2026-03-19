"""Recommendation endpoints — safer product alternatives for Black skin."""
import logging
from fastapi import APIRouter, HTTPException
from app.schemas import RecommendRequest, RecommendResponse, ProductRecommendation
from app.ml.recommender import recommender

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/recommend", tags=["Recommendation"])


@router.post("", response_model=RecommendResponse, summary="Get safer product alternatives")
async def recommend_alternatives(request: RecommendRequest):
    """
    Given the ingredient list of a makeup product, this endpoint:

    1. Identifies high-risk ingredients for Black skin (Fitzpatrick IV-VI)
    2. Applies content-based filtering on the product catalog
    3. Returns the top N safest alternative products

    The recommender scores products by:
    - Lowest overall risk score for Black skin
    - Fewest known irritants, sensitizers, and hyperpigmentation triggers
    - Highest similarity to a \"perfectly safe\" ingredient profile
    """
    if not recommender.is_loaded:
        raise HTTPException(status_code=503, detail="Recommender is not ready")

    try:
        result = recommender.recommend(
            product_ingredients=request.product_ingredients,
            top_n=request.top_n,
            exclude_categories=request.exclude_categories,
        )
    except Exception as exc:
        logger.error(f"Recommendation error: {exc}")
        raise HTTPException(status_code=500, detail="Recommendation failed")

    return RecommendResponse(
        flagged_ingredients=result["flagged_ingredients"],
        safe_alternatives=[ProductRecommendation(**p) for p in result["safe_alternatives"]],
        recommendation_summary=result["recommendation_summary"],
    )
