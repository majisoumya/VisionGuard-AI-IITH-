import json
from pathlib import Path
import joblib
import numpy as np
import pytest

from app.ml.feature_extractor import ImageFeatureExtractor

_project_root = Path(__file__).resolve().parent.parent.parent


def test_model_artifacts_exist():
    """Verify that all required ML artifacts were saved to ml/models."""
    models_dir = _project_root / "ml" / "models"
    assert (models_dir / "quality_classifier.joblib").exists()
    assert (models_dir / "quality_regressor.joblib").exists()
    assert (models_dir / "feature_names.json").exists()
    assert (models_dir / "model_metadata.json").exists()


def test_model_inference_consistency():
    """Verify loading the models and running inference on an extracted feature vector."""
    models_dir = _project_root / "ml" / "models"
    
    clf = joblib.load(models_dir / "quality_classifier.joblib")
    reg = joblib.load(models_dir / "quality_regressor.joblib")
    
    with open(models_dir / "feature_names.json", "r", encoding="utf-8") as f:
        feature_names = json.load(f)
    
    assert len(feature_names) == 15
    assert hasattr(clf, "predict")
    assert hasattr(clf, "predict_proba")
    assert hasattr(reg, "predict")
    
    # Create sample image and extract features
    sample_img = np.random.randint(50, 200, (200, 200, 3), dtype=np.uint8)
    features = ImageFeatureExtractor.extract_features(sample_img)
    vec = features.to_vector().reshape(1, -1)
    
    # Predict class
    pred_cls = clf.predict(vec)[0]
    assert isinstance(pred_cls, str)
    assert pred_cls in clf.classes_
    
    # Predict probabilities
    proba = clf.predict_proba(vec)[0]
    assert len(proba) == len(clf.classes_)
    assert np.isclose(np.sum(proba), 1.0, atol=1e-4)
    assert all(0.0 <= p <= 1.0 for p in proba)
    
    # Predict continuous quality score
    pred_score = float(reg.predict(vec)[0])
    assert 0.0 <= pred_score <= 100.0


def test_evaluation_artifacts_exist():
    """Verify that evaluation reports were saved to ml/evaluation."""
    eval_dir = _project_root / "ml" / "evaluation"
    assert (eval_dir / "evaluation_summary.json").exists()
    assert (eval_dir / "confusion_matrix.txt").exists()
    assert (eval_dir / "feature_importance.txt").exists()

    with open(eval_dir / "evaluation_summary.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        assert "classification" in data
        assert "regression" in data
        assert "feature_importance" in data
