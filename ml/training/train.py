import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Tuple, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

# Ensure project root and backend package are in sys.path
_project_root = Path(__file__).resolve().parent.parent.parent
for p in [_project_root, _project_root / "backend"]:
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from app.ml.feature_extractor import ImageFeatures

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("ml_trainer")


def load_dataset(manifest_path: Path) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
    """
    Loads dataset from manifest CSV and splits by the pre-partitioned disjoint source sets.
    """
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest file not found at: {manifest_path}. Please run generate_dataset.py first.")

    df = pd.read_csv(manifest_path)
    logger.info(f"Loaded {len(df)} total dataset records from {manifest_path.name}")

    feature_cols = ImageFeatures.feature_names()
    for col in feature_cols:
        if col not in df.columns:
            raise ValueError(f"Required feature column '{col}' missing from manifest.")

    train_df = df[df["split"] == "train"].copy()
    test_df = df[df["split"] == "test"].copy()

    logger.info(f"Dataset partition: {len(train_df)} train samples ({train_df['source_id'].nunique()} sources), {len(test_df)} test samples ({test_df['source_id'].nunique()} sources)")
    
    # Assert strict disjointness
    train_sources = set(train_df["source_id"].unique())
    test_sources = set(test_df["source_id"].unique())
    overlap = train_sources.intersection(test_sources)
    if overlap:
        raise ValueError(f"Data leakage detected! Overlapping sources: {overlap}")

    return train_df, test_df, feature_cols


def train_models(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    feature_cols: List[str],
    seed: int = 42,
    n_estimators: int = 150,
) -> Tuple[RandomForestClassifier, RandomForestRegressor, Dict[str, Any]]:
    """
    Trains the defect classification and quality score regression models.
    """
    X_train = train_df[feature_cols].values
    y_train_cls = train_df["category"].values
    y_train_reg = train_df["quality_score"].values

    X_test = test_df[feature_cols].values
    y_test_cls = test_df["category"].values
    y_test_reg = test_df["quality_score"].values

    classes = sorted(list(np.unique(y_train_cls)))
    logger.info(f"Training RandomForestClassifier on {len(classes)} classes: {classes}...")

    # 1. Defect Classification Model
    clf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=12,
        min_samples_split=3,
        min_samples_leaf=1,
        random_state=seed,
        class_weight="balanced",
        n_jobs=-1,
    )
    clf.fit(X_train, y_train_cls)

    # 2. Quality Score Regression Model
    logger.info("Training RandomForestRegressor for continuous quality score estimation...")
    reg = RandomForestRegressor(
        n_estimators=n_estimators,
        max_depth=12,
        min_samples_split=3,
        min_samples_leaf=1,
        random_state=seed,
        n_jobs=-1,
    )
    reg.fit(X_train, y_train_reg)

    # -------------------------------------------------------------
    # Evaluation on Unseen Test Partition
    # -------------------------------------------------------------
    y_pred_cls = clf.predict(X_test)
    y_proba_cls = clf.predict_proba(X_test)
    y_pred_reg = reg.predict(X_test)

    acc = accuracy_score(y_test_cls, y_pred_cls)
    bal_acc = balanced_accuracy_score(y_test_cls, y_pred_cls)
    prec_macro = precision_score(y_test_cls, y_pred_cls, average="macro")
    prec_weighted = precision_score(y_test_cls, y_pred_cls, average="weighted")
    rec_macro = recall_score(y_test_cls, y_pred_cls, average="macro")
    rec_weighted = recall_score(y_test_cls, y_pred_cls, average="weighted")
    f1_macro = f1_score(y_test_cls, y_pred_cls, average="macro")
    f1_weighted = f1_score(y_test_cls, y_pred_cls, average="weighted")

    cls_report = classification_report(y_test_cls, y_pred_cls, target_names=clf.classes_, output_dict=True)
    cm = confusion_matrix(y_test_cls, y_pred_cls, labels=clf.classes_).tolist()

    r2 = r2_score(y_test_reg, y_pred_reg)
    mae = mean_absolute_error(y_test_reg, y_pred_reg)
    rmse = np.sqrt(mean_squared_error(y_test_reg, y_pred_reg))

    # Feature Importance
    importances = clf.feature_importances_
    feat_importance_dict = {
        feat: round(float(imp), 5)
        for feat, imp in sorted(zip(feature_cols, importances), key=lambda x: x[1], reverse=True)
    }

    metrics = {
        "evaluation_timestamp": datetime.now(timezone.utc).isoformat(),
        "random_seed": seed,
        "train_samples": len(train_df),
        "test_samples": len(test_df),
        "classes": list(clf.classes_),
        "classification": {
            "accuracy": round(float(acc), 4),
            "balanced_accuracy": round(float(bal_acc), 4),
            "precision_macro": round(float(prec_macro), 4),
            "precision_weighted": round(float(prec_weighted), 4),
            "recall_macro": round(float(rec_macro), 4),
            "recall_weighted": round(float(rec_weighted), 4),
            "f1_macro": round(float(f1_macro), 4),
            "f1_weighted": round(float(f1_weighted), 4),
            "per_class_report": cls_report,
            "confusion_matrix": {
                "labels": list(clf.classes_),
                "matrix": cm,
            },
        },
        "regression": {
            "r2_score": round(float(r2), 4),
            "mae": round(float(mae), 4),
            "rmse": round(float(rmse), 4),
        },
        "feature_importance": feat_importance_dict,
    }

    return clf, reg, metrics


def save_artifacts(
    clf: RandomForestClassifier,
    reg: RandomForestRegressor,
    metrics: Dict[str, Any],
    feature_cols: List[str],
    models_dir: Path,
    eval_dir: Path,
    version: str = "v1.0.0",
) -> None:
    """
    Persists model joblib files, feature lists, metadata, and evaluation results.
    """
    models_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)

    # 1. Save models
    clf_path = models_dir / "quality_classifier.joblib"
    reg_path = models_dir / "quality_regressor.joblib"
    joblib.dump(clf, clf_path)
    joblib.dump(reg, reg_path)
    logger.info(f"Saved classifier to {clf_path}")
    logger.info(f"Saved regressor to {reg_path}")

    # 2. Save feature names
    features_path = models_dir / "feature_names.json"
    with open(features_path, "w", encoding="utf-8") as f:
        json.dump(feature_cols, f, indent=2)

    # 3. Save model metadata
    metadata = {
        "model_name": "VisionGuard AI Quality Assessment Engine",
        "model_version": version,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "framework": "scikit-learn",
        "classifier_type": "RandomForestClassifier",
        "regressor_type": "RandomForestRegressor",
        "input_features": feature_cols,
        "input_dimension": len(feature_cols),
        "target_classes": list(clf.classes_),
        "num_classes": len(clf.classes_),
        "classifier_hyperparameters": clf.get_params(),
        "regressor_hyperparameters": reg.get_params(),
    }
    metadata_path = models_dir / "model_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    # 4. Save evaluation artifacts
    eval_summary_path = eval_dir / "evaluation_summary.json"
    with open(eval_summary_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    cm_txt_path = eval_dir / "confusion_matrix.txt"
    with open(cm_txt_path, "w", encoding="utf-8") as f:
        f.write("CONFUSION MATRIX\n")
        f.write("Labels: " + ", ".join(metrics["classes"]) + "\n\n")
        f.write(pd.DataFrame(metrics["classification"]["confusion_matrix"]["matrix"],
                             index=metrics["classes"], columns=metrics["classes"]).to_string())

    fi_txt_path = eval_dir / "feature_importance.txt"
    with open(fi_txt_path, "w", encoding="utf-8") as f:
        f.write("FEATURE IMPORTANCE RANKING (GINI IMPORTANCE)\n")
        f.write("="*50 + "\n")
        for feat, imp in metrics["feature_importance"].items():
            f.write(f"{feat:<25}: {imp * 100:.2f}%\n")

    logger.info(f"Saved evaluation artifacts to {eval_dir}")


def main():
    parser = argparse.ArgumentParser(description="VisionGuard AI Model Training Pipeline")
    parser.add_argument("--manifest", type=str, default="ml/datasets/manifest.csv", help="Path to manifest.csv")
    parser.add_argument("--models-dir", type=str, default="ml/models", help="Directory to save trained model artifacts")
    parser.add_argument("--eval-dir", type=str, default="ml/evaluation", help="Directory to save evaluation reports")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--estimators", type=int, default=150, help="Number of trees in RandomForest")
    parser.add_argument("--version", type=str, default="v1.0.0", help="Model version identifier")
    args = parser.parse_args()

    manifest_path = (_project_root / args.manifest).resolve()
    models_dir = (_project_root / args.models_dir).resolve()
    eval_dir = (_project_root / args.eval_dir).resolve()

    train_df, test_df, feature_cols = load_dataset(manifest_path)
    clf, reg, metrics = train_models(
        train_df=train_df,
        test_df=test_df,
        feature_cols=feature_cols,
        seed=args.seed,
        n_estimators=args.estimators,
    )

    save_artifacts(
        clf=clf,
        reg=reg,
        metrics=metrics,
        feature_cols=feature_cols,
        models_dir=models_dir,
        eval_dir=eval_dir,
        version=args.version,
    )

    print("\n" + "="*60)
    print("TRAINING AND EVALUATION RESULTS (TEST SET - ZERO LEAKAGE)")
    print("="*60)
    print(f"Classification Accuracy    : {metrics['classification']['accuracy'] * 100:.2f}%")
    print(f"Balanced Accuracy          : {metrics['classification']['balanced_accuracy'] * 100:.2f}%")
    print(f"Macro F1-Score             : {metrics['classification']['f1_macro'] * 100:.2f}%")
    print(f"Quality Score Regressor R2 : {metrics['regression']['r2_score']:.4f}")
    print(f"Quality Score Regressor MAE: {metrics['regression']['mae']:.2f} pts")
    print("\nTop 5 Most Important Features:")
    for feat, imp in list(metrics['feature_importance'].items())[:5]:
        print(f"  - {feat:<22}: {imp * 100:.2f}%")


if __name__ == "__main__":
    main()
