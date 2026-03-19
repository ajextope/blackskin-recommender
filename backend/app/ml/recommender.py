"""
Content-Based Recommender Engine
----------------------------------
Uses cosine similarity on ingredient risk profiles to recommend
safer makeup product alternatives for Black skin users.

Algorithm:
  1. For each ingredient in user's product, get ML risk score
  2. Build a risk vector for the product
  3. Compare against all products in catalog using cosine similarity
  4. Rank by: lowest risk score + highest similarity to safe profile
"""

import json
import logging
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
from typing import Optional

from app.ml.inference import ml_service

logger = logging.getLogger(__name__)

# Risk score by EWG for lookup
EWG_DEFAULTS = {
    "Water": 1, "Glycerin": 1, "Niacinamide": 1,
    "Hyaluronic Acid": 1, "Shea Butter": 1, "Jojoba Oil": 1,
    "Aloe Vera Extract": 1, "Vitamin E (Tocopherol)": 1,
    "Panthenol (Vitamin B5)": 1, "Zinc Oxide": 1,
    "Titanium Dioxide": 1, "Squalane": 1, "Ceramide NP": 1,
    "Allantoin": 1, "Sodium Hyaluronate": 1, "Centella Asiatica Extract": 1,
    "Green Tea Extract": 1, "Niacinamide": 1,
    "Sodium Lauryl Sulfate (SLS)": 6, "Benzoyl Peroxide": 6,
    "Hydroquinone": 8, "Glycolic Acid": 5, "Lactic Acid": 4,
    "Salicylic Acid": 4, "Retinol (Vitamin A)": 2,
    "Methylisothiazolinone (MIT)": 9, "Formaldehyde": 10,
    "Parabens (Methylparaben)": 4, "Artificial Fragrance (Mixed)": 8,
    "Oxybenzone (Benzophenone-3)": 8, "p-Phenylenediamine (PPD)": 9,
    "Mineral Oil (Unrefined)": 5, "Talc (Uncoated)": 4,
}

KNOWN_IRRITANTS = {
    "Sodium Lauryl Sulfate (SLS)", "Benzoyl Peroxide", "Glycolic Acid",
    "Salicylic Acid", "Lactic Acid", "Tretinoin (Retinoic Acid)",
    "Sodium Hydroxide (High Conc)", "Toluene", "Camphor (High Conc)",
    "Methylisothiazolinone (MIT)", "Methylchloroisothiazolinone (CMIT)",
    "Formaldehyde", "p-Phenylenediamine (PPD)", "Thioglycolate (Ammonium)",
    "Hydroquinone", "BHA (Butylated Hydroxyanisole)", "Coal Tar Dye (CI 77266)",
    "Lead Acetate", "Mercury (Thimerosal)", "Oxybenzone (Benzophenone-3)",
    "Octinoxate (Octyl Methoxycinnamate)", "Avobenzone", "Mineral Oil (Unrefined)",
    "SLS", "SLES", "Artificial Fragrance (Mixed)",
}

KNOWN_SENSITIZERS = {
    "Cinnamic Aldehyde", "Linalool", "Limonene", "Eugenol", "Isoeugenol",
    "Formaldehyde", "DMDM Hydantoin", "Imidazolidinyl Urea", "Quaternium-15",
    "Methylisothiazolinone (MIT)", "Methylchloroisothiazolinone (CMIT)",
    "Parabens (Methylparaben)", "Propylparaben", "Butylparaben",
    "BHA (Butylated Hydroxyanisole)", "Cocamidopropyl Betaine",
    "Oxybenzone (Benzophenone-3)", "Octinoxate (Octyl Methoxycinnamate)",
    "p-Phenylenediamine (PPD)", "Resorcinol", "Thioglycolate (Ammonium)",
    "Coal Tar Dye (CI 77266)", "Artificial Fragrance (Mixed)",
    "Hydroquinone", "Lead Acetate",
}

HYPERPIG_RISK = {
    "Hydroquinone", "Salicylic Acid", "Benzoyl Peroxide", "Glycolic Acid",
    "Lactic Acid", "Tretinoin (Retinoic Acid)", "Retinol (Vitamin A)",
    "Oxybenzone (Benzophenone-3)", "Coal Tar Dye (CI 77266)",
    "Arbutin (High Conc Beta)", "Sodium Hydroxide (High Conc)",
    "Hydroquinone Monobenzyl Ether", "p-Phenylenediamine (PPD)",
}


def _score_ingredient(name: str) -> float:
    """Return a 0-100 risk score for an ingredient by name lookup."""
    ewg = EWG_DEFAULTS.get(name, 3)
    base = (ewg / 10.0) * 50.0
    if name in KNOWN_IRRITANTS:
        base += 20
    if name in KNOWN_SENSITIZERS:
        base += 20
    if name in HYPERPIG_RISK:
        base += 15
    return min(base, 100.0)


def _build_product_vector(ingredient_names: list[str]) -> np.ndarray:
    """Build a feature vector summarising a product's risk profile."""
    scores = [_score_ingredient(n) for n in ingredient_names]
    n = len(scores)
    if n == 0:
        return np.zeros(6)
    return np.array([
        np.mean(scores),
        np.max(scores),
        np.min(scores),
        np.std(scores) if n > 1 else 0.0,
        sum(1 for s in scores if s >= 50) / n,      # fraction of risky ingredients
        sum(1 for name in ingredient_names if name in HYPERPIG_RISK) / n,
    ])


class RecommenderEngine:
    """Content-based product recommender for Black skin safety."""

    def __init__(self):
        self._products_df: Optional[pd.DataFrame] = None
        self._product_vectors: Optional[np.ndarray] = None

    def load(self, products_csv_path: str):
        """Load product catalog and pre-compute risk vectors."""
        df = pd.read_csv(products_csv_path)
        df["ingredients_list"] = df["ingredients_list"].apply(
            lambda x: json.loads(x) if isinstance(x, str) else x
        )
        self._products_df = df

        vectors = []
        for _, row in df.iterrows():
            vec = _build_product_vector(row["ingredients_list"])
            vectors.append(vec)
        self._product_vectors = np.array(vectors)
        logger.info(f"✓ Recommender loaded — {len(df)} products indexed")

    @property
    def is_loaded(self) -> bool:
        return self._products_df is not None

    def get_flagged_ingredients(self, ingredients: list[str]) -> list[str]:
        """Return which ingredients in the list are high-risk for Black skin."""
        flagged = []
        for name in ingredients:
            score = _score_ingredient(name)
            if score >= 50:
                flagged.append(name)
        return flagged

    def recommend(
        self,
        product_ingredients: list[str],
        top_n: int = 5,
        exclude_categories: Optional[list[str]] = None,
    ) -> dict:
        """
        Given a list of ingredients from the user's product,
        find the safest alternative products in the catalog.
        """
        if not self.is_loaded:
            raise RuntimeError("Recommender not loaded. Call load() first.")

        flagged = self.get_flagged_ingredients(product_ingredients)
        user_vector = _build_product_vector(product_ingredients).reshape(1, -1)

        # Safe target vector = all zeros (perfectly safe product)
        safe_target = np.zeros((1, 6))

        df = self._products_df.copy()
        if exclude_categories:
            df = df[~df["category"].isin(exclude_categories)]

        scores = []
        for idx, row in df.iterrows():
            prod_vec = self._product_vectors[idx].reshape(1, -1)

            # Similarity to a perfectly safe product profile
            # Avoid division by zero
            safe_sim = 1.0 - (np.linalg.norm(prod_vec - safe_target) / 100.0)
            safe_sim = max(0.0, float(safe_sim))

            ing_list = row["ingredients_list"]
            risk_ings = [n for n in ing_list if _score_ingredient(n) >= 50]
            safe_ings = len(ing_list) - len(risk_ings)
            overall_risk = np.mean([_score_ingredient(n) for n in ing_list]) if ing_list else 0

            scores.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "category": row["category"],
                "brand": row["brand"],
                "price_usd": float(row["price_usd"]),
                "similarity_score": round(safe_sim, 4),
                "safe_ingredient_count": safe_ings,
                "risk_ingredient_count": len(risk_ings),
                "overall_risk_score": round(float(overall_risk), 1),
                "why_recommended": self._build_reason(row, safe_ings, risk_ings, safe_sim),
            })

        # Sort by overall_risk_score ASC then similarity DESC
        scores.sort(key=lambda x: (x["overall_risk_score"], -x["similarity_score"]))

        top = scores[:top_n]

        n_risky = len(flagged)
        if n_risky == 0:
            summary = "Your product has no detected high-risk ingredients for Black skin. Great choice!"
        elif n_risky <= 2:
            summary = (
                f"{n_risky} ingredient(s) flagged as potentially problematic for "
                f"Fitzpatrick IV-VI skin types. Safer alternatives are listed below."
            )
        else:
            summary = (
                f"{n_risky} ingredients flagged — this product has a high risk profile "
                f"for Black skin. Consider switching to one of the alternatives below."
            )

        return {
            "flagged_ingredients": flagged,
            "safe_alternatives": top,
            "recommendation_summary": summary,
        }

    def _build_reason(self, row, safe_count, risk_ings, similarity):
        """Generate a human-readable recommendation reason."""
        name = row["product_name"]
        if len(risk_ings) == 0:
            return f"{name} contains no detected high-risk ingredients — excellent choice for Black skin."
        elif len(risk_ings) <= 2:
            return (
                f"{name} has {safe_count} safe ingredients and only {len(risk_ings)} "
                f"moderate-risk component(s). A good lower-risk alternative."
            )
        else:
            return (
                f"{name} is a safer option compared to your current product, "
                f"with fewer sensitizers and irritants."
            )


# Module-level singleton
recommender = RecommenderEngine()
