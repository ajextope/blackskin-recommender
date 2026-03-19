"""
Model Training Pipeline
-----------------------
Trains and evaluates:
  1. Random Forest (primary)
  2. Support Vector Machine
  3. Gradient Boosting (scikit-learn, no xgboost dependency)

Saves best model + preprocessor to ml_models/
Run: python train_model.py
"""

import os
import sys
import json
import joblib
import warnings
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
from sklearn.feature_selection import SelectKBest, f_classif

warnings.filterwarnings("ignore")

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_BACKEND_DIR = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", ".."))

DATA_PATH    = os.path.join(_BACKEND_DIR, "data", "processed", "ingredients_curated.csv")
MODELS_DIR   = os.path.join(_BACKEND_DIR, "ml_models")
RESULTS_PATH = os.path.join(MODELS_DIR, "training_results.json")

FEATURE_COLS = [
    "molecular_weight", "logp", "tpsa",
    "h_donors", "h_acceptors", "rotatable_bonds",
    "ewg_score", "known_irritant", "known_sensitizer",
    "hyperpigmentation_risk", "lipophilicity_flag",
    "high_ewg_flag", "dual_risk_flag", "molecular_complexity",
    "mw_normalized", "logp_normalized", "tpsa_normalized",
]
TARGET_COL = "sensitive_label"

os.makedirs(MODELS_DIR, exist_ok=True)


def load_data():
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURE_COLS].fillna(0)
    y = df[TARGET_COL]
    print(f"[✓] Loaded {len(df)} samples | Features: {len(FEATURE_COLS)}")
    print(f"    Class distribution — Sensitive: {y.sum()} | Safe: {(y==0).sum()}")
    return X, y, df


def build_pipelines():
    return {
        "RandomForest": Pipeline([
            ("scaler", StandardScaler()),
            ("selector", SelectKBest(f_classif, k=12)),
            ("clf", RandomForestClassifier(
                n_estimators=200,
                max_depth=8,
                min_samples_split=3,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1
            )),
        ]),
        "SVM": Pipeline([
            ("scaler", StandardScaler()),
            ("selector", SelectKBest(f_classif, k=12)),
            ("clf", SVC(
                kernel="rbf",
                C=10,
                gamma="scale",
                class_weight="balanced",
                probability=True,
                random_state=42
            )),
        ]),
        "GradientBoosting": Pipeline([
            ("scaler", StandardScaler()),
            ("selector", SelectKBest(f_classif, k=12)),
            ("clf", GradientBoostingClassifier(
                n_estimators=150,
                learning_rate=0.1,
                max_depth=4,
                subsample=0.8,
                random_state=42
            )),
        ]),
    }


def evaluate_model(name, pipeline, X_train, X_test, y_train, y_test):
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    results = {
        "model": name,
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1_score": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, y_prob), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }

    # 5-fold CV on full dataset
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    import numpy as np
    X_full = pd.concat([X_train, X_test])
    y_full = pd.concat([y_train, y_test])
    cv_scores = cross_val_score(pipeline, X_full, y_full, cv=cv, scoring="f1")
    results["cv_f1_mean"] = round(float(np.mean(cv_scores)), 4)
    results["cv_f1_std"] = round(float(np.std(cv_scores)), 4)

    print(f"\n  [{name}]")
    print(f"    Accuracy  : {results['accuracy']}")
    print(f"    Precision : {results['precision']}")
    print(f"    Recall    : {results['recall']}")
    print(f"    F1-Score  : {results['f1_score']}")
    print(f"    ROC-AUC   : {results['roc_auc']}")
    print(f"    CV F1     : {results['cv_f1_mean']} ± {results['cv_f1_std']}")
    return results


def extract_feature_importance(pipeline, feature_names):
    """Extract feature importances from the trained pipeline."""
    selector = pipeline.named_steps["selector"]
    clf = pipeline.named_steps["clf"]
    selected_mask = selector.get_support()
    selected_features = [f for f, m in zip(feature_names, selected_mask) if m]

    importance = {}
    if hasattr(clf, "feature_importances_"):
        for feat, imp in zip(selected_features, clf.feature_importances_):
            importance[feat] = round(float(imp), 5)
    return importance


def main():
    print("=" * 60)
    print("  BlackSkin ML — Model Training Pipeline")
    print("=" * 60)

    X, y, df = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipelines = build_pipelines()
    all_results = []

    for name, pipe in pipelines.items():
        res = evaluate_model(name, pipe, X_train, X_test, y_train, y_test)
        res["feature_importance"] = extract_feature_importance(pipe, FEATURE_COLS)
        all_results.append(res)

    # Select best model by F1
    best = max(all_results, key=lambda r: r["f1_score"])
    print(f"\n[✓] Best model: {best['model']} (F1={best['f1_score']})")

    # Re-train best on full data and save
    best_pipeline = pipelines[best["model"]]
    best_pipeline.fit(X, y)

    model_meta = {
        "best_model": best["model"],
        "feature_columns": FEATURE_COLS,
        "target_column": TARGET_COL,
        "classes": ["safe", "sensitive"],
        "all_results": all_results,
    }

    joblib.dump(best_pipeline, os.path.join(MODELS_DIR, "best_model.pkl"))
    joblib.dump(FEATURE_COLS, os.path.join(MODELS_DIR, "feature_columns.pkl"))

    with open(RESULTS_PATH, "w") as f:
        json.dump(model_meta, f, indent=2)

    # Also save all pipelines for comparison
    for name, pipe in pipelines.items():
        pipe.fit(X, y)
        joblib.dump(pipe, os.path.join(MODELS_DIR, f"{name.lower()}_model.pkl"))

    print(f"[✓] Models saved to {MODELS_DIR}/")
    print(f"[✓] Training results saved to {RESULTS_PATH}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
