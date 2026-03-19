"""Ingredient and Product catalog endpoints."""
import json
import logging
import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from pathlib import Path
from app.core.config import settings

logger = logging.getLogger(__name__)

ingredients_router = APIRouter(prefix="/ingredients", tags=["Ingredients"])
products_router = APIRouter(prefix="/products", tags=["Products"])

# In-memory cache loaded at startup
_ingredients_df: pd.DataFrame = None
_products_df: pd.DataFrame = None


def _load_data():
    global _ingredients_df, _products_df
    data_dir = Path(settings.DATA_DIR)
    ing_path = data_dir / "ingredients_curated.csv"
    prod_path = data_dir / "products_catalog.csv"

    if ing_path.exists():
        _ingredients_df = pd.read_csv(ing_path)
    if prod_path.exists():
        _products_df = pd.read_csv(prod_path)
        _products_df["ingredients_list"] = _products_df["ingredients_list"].apply(
            lambda x: json.loads(x) if isinstance(x, str) else x
        )


def get_ingredients_df() -> pd.DataFrame:
    if _ingredients_df is None:
        _load_data()
    return _ingredients_df


def get_products_df() -> pd.DataFrame:
    if _products_df is None:
        _load_data()
    return _products_df


# ── Ingredients ───────────────────────────────────────────────────────────────

@ingredients_router.get("", summary="List all ingredients")
async def list_ingredients(
    category: str = Query(None, description="Filter by category"),
    sensitive: bool = Query(None, description="Filter by sensitivity label"),
    search: str = Query(None, description="Search ingredient name"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    df = get_ingredients_df()
    if df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")

    if category:
        df = df[df["category"].str.lower() == category.lower()]
    if sensitive is not None:
        df = df[df["sensitive_label"] == int(sensitive)]
    if search:
        df = df[df["ingredient_name"].str.lower().str.contains(search.lower(), na=False)]

    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = df.iloc[start:end]

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "results": page_df.fillna("").to_dict(orient="records"),
    }


@ingredients_router.get("/categories", summary="List ingredient categories")
async def get_categories():
    df = get_ingredients_df()
    if df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    cats = sorted(df["category"].dropna().unique().tolist())
    return {"categories": cats}


@ingredients_router.get("/risky", summary="List high-risk ingredients for Black skin")
async def get_risky_ingredients():
    df = get_ingredients_df()
    if df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    risky = df[df["sensitive_label"] == 1].sort_values("ewg_score", ascending=False)
    return {
        "count": len(risky),
        "ingredients": risky[["ingredient_id", "ingredient_name", "category",
                               "ewg_score", "known_irritant", "known_sensitizer",
                               "hyperpigmentation_risk", "black_skin_note"]].fillna("").to_dict(orient="records"),
    }


@ingredients_router.get("/{ingredient_id}", summary="Get ingredient by ID")
async def get_ingredient(ingredient_id: str):
    df = get_ingredients_df()
    if df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    row = df[df["ingredient_id"] == ingredient_id]
    if row.empty:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    return row.fillna("").to_dict(orient="records")[0]


# ── Products ──────────────────────────────────────────────────────────────────

@products_router.get("", summary="List all products")
async def list_products(
    category: str = Query(None),
    brand: str = Query(None),
    max_risk: float = Query(None, ge=0, le=100, description="Max overall risk score"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    df = get_products_df()
    if df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")

    if category:
        df = df[df["category"].str.lower() == category.lower()]
    if brand:
        df = df[df["brand"].str.lower().str.contains(brand.lower(), na=False)]

    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = df.iloc[start:end]

    results = page_df.fillna("").to_dict(orient="records")
    return {"total": total, "page": page, "page_size": page_size, "results": results}


@products_router.get("/{product_id}", summary="Get product by ID")
async def get_product(product_id: str):
    df = get_products_df()
    if df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    row = df[df["product_id"] == product_id]
    if row.empty:
        raise HTTPException(status_code=404, detail="Product not found")
    return row.fillna("").to_dict(orient="records")[0]
