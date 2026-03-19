"""
Backend tests for BlackSkin ML System.
Run: pytest tests/ -v
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ── Unit tests: ML Inference ──────────────────────────────────────────────────

class TestMLInference:
    """Test the ML inference service logic without loading a real model."""

    def test_feature_engineering_defaults(self):
        """Feature engineering should fill defaults for missing values."""
        from app.ml.inference import MLInferenceService
        svc = MLInferenceService.__new__(MLInferenceService)

        features = svc._engineer_features({
            "logp": 5.0,
            "ewg_score": 8,
            "known_irritant": True,
            "known_sensitizer": True,
            "hyperpigmentation_risk": True,
        })
        assert features["lipophilicity_flag"] == 1   # logp > 4
        assert features["high_ewg_flag"] == 1         # ewg >= 7
        assert features["dual_risk_flag"] == 1         # both irritant + sensitizer
        assert features["molecular_weight"] == 200.0   # default

    def test_feature_engineering_safe_ingredient(self):
        """Safe ingredient with low logp should have no risk flags."""
        from app.ml.inference import MLInferenceService
        svc = MLInferenceService.__new__(MLInferenceService)

        features = svc._engineer_features({
            "molecular_weight": 92.1,
            "logp": -1.76,
            "tpsa": 60.7,
            "ewg_score": 1,
            "known_irritant": False,
            "known_sensitizer": False,
            "hyperpigmentation_risk": False,
        })
        assert features["lipophilicity_flag"] == 0
        assert features["high_ewg_flag"] == 0
        assert features["dual_risk_flag"] == 0

    def test_risk_level_critical(self):
        """High confidence + all flags should produce critical risk."""
        from app.ml.inference import MLInferenceService
        svc = MLInferenceService.__new__(MLInferenceService)

        level, score = svc._compute_risk_level(0.95, {
            "hyperpigmentation_risk": 1,
            "dual_risk_flag": 1,
            "high_ewg_flag": 1,
            "lipophilicity_flag": 1,
        })
        assert level == "critical"
        assert score >= 85

    def test_risk_level_low(self):
        """Low confidence + no flags should produce low risk."""
        from app.ml.inference import MLInferenceService
        svc = MLInferenceService.__new__(MLInferenceService)

        level, score = svc._compute_risk_level(0.2, {})
        assert level == "low"
        assert score < 40

    def test_risk_factors_returns_correct_advisories(self):
        """Risk factors should match triggered flags."""
        from app.ml.inference import MLInferenceService
        svc = MLInferenceService.__new__(MLInferenceService)

        factors = svc._get_risk_factors({
            "known_irritant": 1,
            "known_sensitizer": 0,
            "hyperpigmentation_risk": 1,
            "dual_risk_flag": 0,
            "high_ewg_flag": 0,
            "lipophilicity_flag": 0,
        })
        assert len(factors) == 2
        assert any("irritant" in f.lower() for f in factors)
        assert any("hyperpigmentation" in f.lower() or "PIH" in f for f in factors)


# ── Unit tests: Recommender ───────────────────────────────────────────────────

class TestRecommender:
    """Test recommender ingredient scoring and flagging logic."""

    def test_safe_ingredient_low_score(self):
        """Safe ingredients should score below 50."""
        from app.ml.recommender import _score_ingredient
        score = _score_ingredient("Water")
        assert score < 50

    def test_risky_ingredient_high_score(self):
        """Known irritant+sensitizer should score >= 50."""
        from app.ml.recommender import _score_ingredient
        score = _score_ingredient("Sodium Lauryl Sulfate (SLS)")
        assert score >= 50

    def test_hydroquinone_critical(self):
        """Hydroquinone should be flagged as very high risk."""
        from app.ml.recommender import _score_ingredient
        score = _score_ingredient("Hydroquinone")
        assert score >= 70

    def test_build_product_vector_shape(self):
        """Product vector should always be length 6."""
        from app.ml.recommender import _build_product_vector
        vec = _build_product_vector(["Water", "Glycerin", "Niacinamide"])
        assert len(vec) == 6

    def test_build_product_vector_all_safe(self):
        """All-safe product should have low mean and max scores."""
        from app.ml.recommender import _build_product_vector
        vec = _build_product_vector(["Water", "Glycerin", "Aloe Vera Extract"])
        assert vec[0] < 50   # mean
        assert vec[4] == 0   # fraction risky

    def test_flag_risky_ingredients(self):
        """Flagging should identify only high-score ingredients."""
        from app.ml.recommender import RecommenderEngine
        engine = RecommenderEngine.__new__(RecommenderEngine)
        flagged = engine.get_flagged_ingredients([
            "Water", "Glycerin", "Hydroquinone", "Sodium Lauryl Sulfate (SLS)"
        ])
        assert "Hydroquinone" in flagged
        assert "Sodium Lauryl Sulfate (SLS)" in flagged
        assert "Water" not in flagged
        assert "Glycerin" not in flagged


# ── Integration tests: Dataset ────────────────────────────────────────────────

class TestDataset:
    """Test the curated dataset integrity."""

    @pytest.fixture(scope="class")
    def df(self):
        import pandas as pd
        path = os.path.join(os.path.dirname(__file__), "../data/processed/ingredients_curated.csv")
        if not os.path.exists(path):
            pytest.skip("Dataset not generated yet. Run generate_dataset.py first.")
        return pd.read_csv(path)

    def test_dataset_loaded(self, df):
        assert len(df) >= 50

    def test_required_columns_present(self, df):
        required = ["ingredient_name", "category", "ewg_score",
                    "known_irritant", "sensitive_label", "molecular_weight"]
        for col in required:
            assert col in df.columns, f"Missing column: {col}"

    def test_binary_labels(self, df):
        assert set(df["sensitive_label"].unique()).issubset({0, 1})

    def test_no_null_names(self, df):
        assert df["ingredient_name"].isnull().sum() == 0

    def test_ewg_score_range(self, df):
        assert df["ewg_score"].min() >= 1
        assert df["ewg_score"].max() <= 10

    def test_both_classes_present(self, df):
        assert 0 in df["sensitive_label"].values
        assert 1 in df["sensitive_label"].values

    def test_sensitive_count_reasonable(self, df):
        """At least 30% and at most 70% should be sensitive."""
        ratio = df["sensitive_label"].mean()
        assert 0.30 <= ratio <= 0.70, f"Class balance seems off: {ratio:.2%}"


# ── Integration tests: Model Artifacts ────────────────────────────────────────

class TestModelArtifacts:
    """Test saved model files exist and are loadable."""

    @pytest.fixture(scope="class")
    def models_dir(self):
        path = os.path.join(os.path.dirname(__file__), "../ml_models")
        if not os.path.exists(path):
            pytest.skip("ml_models directory not found. Run train_model.py first.")
        return path

    def test_best_model_exists(self, models_dir):
        assert os.path.exists(os.path.join(models_dir, "best_model.pkl"))

    def test_feature_columns_exist(self, models_dir):
        assert os.path.exists(os.path.join(models_dir, "feature_columns.pkl"))

    def test_training_results_exist(self, models_dir):
        assert os.path.exists(os.path.join(models_dir, "training_results.json"))

    def test_model_loadable(self, models_dir):
        import joblib
        model = joblib.load(os.path.join(models_dir, "best_model.pkl"))
        assert hasattr(model, "predict")
        assert hasattr(model, "predict_proba")

    def test_model_prediction_shape(self, models_dir):
        import joblib
        import pandas as pd
        model = joblib.load(os.path.join(models_dir, "best_model.pkl"))
        feature_cols = joblib.load(os.path.join(models_dir, "feature_columns.pkl"))

        sample = pd.DataFrame([{col: 0.0 for col in feature_cols}])
        preds = model.predict(sample)
        proba = model.predict_proba(sample)

        assert len(preds) == 1
        assert proba.shape == (1, 2)
        assert preds[0] in [0, 1]

    def test_training_results_structure(self, models_dir):
        import json
        with open(os.path.join(models_dir, "training_results.json")) as f:
            meta = json.load(f)

        assert "best_model" in meta
        assert "feature_columns" in meta
        assert "all_results" in meta
        assert len(meta["all_results"]) >= 1

        best = meta["best_model"]
        result = next((r for r in meta["all_results"] if r["model"] == best), None)
        assert result is not None
        assert result["f1_score"] >= 0.7, "F1-score below acceptable threshold"
