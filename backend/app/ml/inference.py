"""
ML Inference Service
--------------------
Loads trained models and runs predictions on ingredient features.
Handles feature engineering, prediction, confidence scoring, and
risk classification tailored for Black skin (Fitzpatrick IV-VI).
"""

import os
import json
import logging
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

FEATURE_COLS = [
    "molecular_weight", "logp", "tpsa",
    "h_donors", "h_acceptors", "rotatable_bonds",
    "ewg_score", "known_irritant", "known_sensitizer",
    "hyperpigmentation_risk", "lipophilicity_flag",
    "high_ewg_flag", "dual_risk_flag", "molecular_complexity",
    "mw_normalized", "logp_normalized", "tpsa_normalized",
]

# Normalization stats computed from the training dataset
NORM_STATS = {
    "molecular_weight": {"mean": 283.6, "std": 195.8},
    "logp":             {"mean": 3.12,  "std": 3.89},
    "tpsa":             {"mean": 57.3,  "std": 52.4},
}

# EWG score thresholds
EWG_HIGH_THRESHOLD = 7

# Black-skin specific risk advisories
RISK_ADVISORIES = {
    "hyperpigmentation_risk": "High risk of post-inflammatory hyperpigmentation (PIH) on Fitzpatrick IV-VI skin types.",
    "known_irritant": "Known skin irritant — may cause inflammation which leads to PIH in darker skin tones.",
    "known_sensitizer": "Skin sensitizer — repeated exposure may cause allergic contact dermatitis.",
    "high_ewg_flag": "EWG hazard score ≥ 7 — classified as high concern by the Environmental Working Group.",
    "dual_risk_flag": "Both irritant and sensitizer — compound risk profile for Black skin.",
    "lipophilicity_flag": "High lipophilicity (LogP > 4) — enhanced skin penetration potential.",
}

RECOMMENDATIONS = {
    "critical": (
        "AVOID this ingredient. It poses a critical safety risk for Black skin, "
        "including risk of ochronosis, irreversible hyperpigmentation, or toxic reactions."
    ),
    "high": (
        "Use with extreme caution. This ingredient has a high sensitivity profile for "
        "Fitzpatrick IV-VI skin types. Consult a dermatologist before use."
    ),
    "medium": (
        "Use cautiously. Perform a patch test 48 hours before full application. "
        "Monitor for redness, darkening, or irritation on darker skin tones."
    ),
    "low": (
        "Generally well-tolerated on Black skin. Standard patch test recommended "
        "for new products."
    ),
}


class MLInferenceService:
    """Singleton ML inference service."""

    _instance = None
    _model = None
    _training_results = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self, models_dir: str):
        """Load model artifacts from disk."""
        models_path = Path(models_dir)
        model_file = models_path / "best_model.pkl"
        results_file = models_path / "training_results.json"

        if not model_file.exists():
            raise FileNotFoundError(f"Model not found at {model_file}")

        self._model = joblib.load(model_file)
        logger.info("✓ ML model loaded")

        if results_file.exists():
            with open(results_file) as f:
                self._training_results = json.load(f)
            logger.info(f"✓ Training results loaded — best model: {self._training_results.get('best_model')}")

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def model_info(self) -> dict:
        if not self._training_results:
            return {"status": "loaded"}
        results = self._training_results.get("all_results", [])
        best_name = self._training_results.get("best_model", "Unknown")
        best = next((r for r in results if r["model"] == best_name), {})
        return {
            "best_model": best_name,
            "f1_score": best.get("f1_score"),
            "accuracy": best.get("accuracy"),
            "roc_auc": best.get("roc_auc"),
            "cv_f1_mean": best.get("cv_f1_mean"),
            "feature_importance": best.get("feature_importance", {}),
        }

    def _engineer_features(self, data: dict) -> dict:
        """Compute derived features from raw input."""
        mw = data.get("molecular_weight") or 200.0
        logp = data.get("logp") or 2.0
        tpsa = data.get("tpsa") or 50.0
        h_don = data.get("h_donors") or 1
        h_acc = data.get("h_acceptors") or 2
        rot = data.get("rotatable_bonds") or 3
        ewg = data.get("ewg_score") or 3
        irritant = int(data.get("known_irritant") or False)
        sensitizer = int(data.get("known_sensitizer") or False)
        hyperpig = int(data.get("hyperpigmentation_risk") or False)

        mw_norm = (mw - NORM_STATS["molecular_weight"]["mean"]) / NORM_STATS["molecular_weight"]["std"]
        logp_norm = (logp - NORM_STATS["logp"]["mean"]) / NORM_STATS["logp"]["std"]
        tpsa_norm = (tpsa - NORM_STATS["tpsa"]["mean"]) / NORM_STATS["tpsa"]["std"]

        return {
            "molecular_weight": mw,
            "logp": logp,
            "tpsa": tpsa,
            "h_donors": h_don,
            "h_acceptors": h_acc,
            "rotatable_bonds": rot,
            "ewg_score": ewg,
            "known_irritant": irritant,
            "known_sensitizer": sensitizer,
            "hyperpigmentation_risk": hyperpig,
            "lipophilicity_flag": int(logp > 4.0),
            "high_ewg_flag": int(ewg >= EWG_HIGH_THRESHOLD),
            "dual_risk_flag": int(irritant and sensitizer),
            "molecular_complexity": h_don + h_acc + rot,
            "mw_normalized": mw_norm,
            "logp_normalized": logp_norm,
            "tpsa_normalized": tpsa_norm,
        }

    def _compute_risk_level(self, confidence: float, features: dict) -> tuple[str, float]:
        """Compute risk level and 0-100 risk score."""
        base_score = confidence * 60.0

        # Additive modifiers
        if features.get("hyperpigmentation_risk"):
            base_score += 20
        if features.get("dual_risk_flag"):
            base_score += 15
        if features.get("high_ewg_flag"):
            base_score += 10
        if features.get("lipophilicity_flag"):
            base_score += 5

        risk_score = min(base_score, 100.0)

        if risk_score >= 85:
            level = "critical"
        elif risk_score >= 65:
            level = "high"
        elif risk_score >= 40:
            level = "medium"
        else:
            level = "low"

        return level, round(risk_score, 1)

    def _get_risk_factors(self, features: dict) -> list[str]:
        """Return human-readable list of triggered risk factors."""
        factors = []
        for flag, advisory in RISK_ADVISORIES.items():
            if features.get(flag):
                factors.append(advisory)
        return factors

    def predict(self, ingredient_name: str, raw_data: dict) -> dict:
        """Run prediction for a single ingredient."""
        if not self.is_loaded:
            raise RuntimeError("ML model not loaded. Call load() first.")

        features = self._engineer_features(raw_data)
        X = pd.DataFrame([features])[FEATURE_COLS]

        proba = self._model.predict_proba(X)[0]
        pred_class = int(self._model.predict(X)[0])
        confidence = float(proba[pred_class])
        sensitive_prob = float(proba[1])

        prediction_label = "sensitive" if pred_class == 1 else "safe"
        risk_level, risk_score = self._compute_risk_level(sensitive_prob, features)
        risk_factors = self._get_risk_factors(features)
        recommendation = RECOMMENDATIONS[risk_level]

        model_name = self._training_results.get("best_model", "RandomForest") if self._training_results else "RandomForest"

        return {
            "ingredient_name": ingredient_name,
            "prediction": prediction_label,
            "confidence": round(confidence, 4),
            "risk_level": risk_level,
            "risk_score": risk_score,
            "top_risk_factors": risk_factors,
            "black_skin_recommendation": recommendation,
            "model_used": model_name,
            "feature_snapshot": features,
        }

    def predict_batch(self, ingredients: list[dict]) -> list[dict]:
        """Run predictions for multiple ingredients."""
        return [
            self.predict(ing["ingredient_name"], ing)
            for ing in ingredients
        ]


# Module-level singleton
ml_service = MLInferenceService()
