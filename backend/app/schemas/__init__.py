"""Pydantic schemas for API validation."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime


# ─── Ingredient Schemas ──────────────────────────────────────────────────────

class IngredientBase(BaseModel):
    ingredient_name: str
    category: str
    molecular_weight: Optional[float] = None
    logp: Optional[float] = None
    tpsa: Optional[float] = None
    h_donors: Optional[int] = None
    h_acceptors: Optional[int] = None
    rotatable_bonds: Optional[int] = None
    ewg_score: Optional[int] = None
    known_irritant: bool = False
    known_sensitizer: bool = False
    hyperpigmentation_risk: bool = False
    black_skin_note: Optional[str] = None


class IngredientOut(IngredientBase):
    ingredient_id: str
    sensitive_label: int
    lipophilicity_flag: int
    high_ewg_flag: int
    dual_risk_flag: int
    molecular_complexity: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Prediction Schemas ───────────────────────────────────────────────────────

class PredictRequest(BaseModel):
    ingredient_name: str = Field(..., min_length=2, max_length=200,
                                 examples=["Sodium Lauryl Sulfate"])
    molecular_weight: Optional[float] = Field(None, ge=0, le=10000)
    logp: Optional[float] = Field(None, ge=-20, le=30)
    tpsa: Optional[float] = Field(None, ge=0, le=500)
    h_donors: Optional[int] = Field(None, ge=0, le=50)
    h_acceptors: Optional[int] = Field(None, ge=0, le=50)
    rotatable_bonds: Optional[int] = Field(None, ge=0, le=100)
    ewg_score: Optional[int] = Field(None, ge=1, le=10)
    known_irritant: bool = False
    known_sensitizer: bool = False
    hyperpigmentation_risk: bool = False


class PredictResponse(BaseModel):
    ingredient_name: str
    prediction: str          # "sensitive" | "safe"
    confidence: float        # 0.0 – 1.0
    risk_level: str          # "low" | "medium" | "high" | "critical"
    risk_score: float        # 0.0 – 100.0
    top_risk_factors: list[str]
    black_skin_recommendation: str
    model_used: str
    from_cache: bool = False


class BatchPredictRequest(BaseModel):
    ingredients: list[PredictRequest] = Field(..., min_length=1, max_length=50)


class BatchPredictResponse(BaseModel):
    results: list[PredictResponse]
    total_ingredients: int
    sensitive_count: int
    safe_count: int
    overall_product_risk: str


# ─── Recommendation Schemas ───────────────────────────────────────────────────

class RecommendRequest(BaseModel):
    product_ingredients: list[str] = Field(
        ..., min_length=1, max_length=100,
        description="List of ingredient names in the current product"
    )
    top_n: int = Field(default=5, ge=1, le=20)
    exclude_categories: Optional[list[str]] = None


class ProductRecommendation(BaseModel):
    product_id: str
    product_name: str
    category: str
    brand: str
    price_usd: float
    similarity_score: float
    safe_ingredient_count: int
    risk_ingredient_count: int
    overall_risk_score: float
    why_recommended: str


class RecommendResponse(BaseModel):
    flagged_ingredients: list[str]
    safe_alternatives: list[ProductRecommendation]
    recommendation_summary: str


# ─── Product Schemas ──────────────────────────────────────────────────────────

class ProductOut(BaseModel):
    product_id: str
    product_name: str
    category: str
    brand: str
    price_usd: float
    description: str
    ingredients_list: list[str]
    overall_risk_score: float

    class Config:
        from_attributes = True


# ─── Auth / User Schemas ──────────────────────────────────────────────────────

class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=200)
    password: str = Field(..., min_length=8)
    fitzpatrick_type: Optional[int] = Field(None, ge=1, le=6)
    skin_concerns: list[str] = []

    @field_validator("fitzpatrick_type")
    @classmethod
    def validate_fitzpatrick(cls, v):
        if v is not None and v not in [1, 2, 3, 4, 5, 6]:
            raise ValueError("Fitzpatrick type must be 1-6")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    fitzpatrick_type: Optional[int]
    skin_concerns: list[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ─── Stats / Health ───────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    cache: str
    ml_model: str


class StatsResponse(BaseModel):
    total_ingredients: int
    sensitive_ingredients: int
    safe_ingredients: int
    total_products: int
    total_predictions: int
    model_info: dict
