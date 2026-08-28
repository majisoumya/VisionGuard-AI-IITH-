import json
import numpy as np
import pytest
from app.ml.feature_extractor import ImageFeatureExtractor
from app.ml.model_loader import MLModelManager


def test_feature_ordering_strictly_matches_schema():
    """Verify that ImageFeatures.to_vector() output ordering strictly matches feature_names.json."""
    extractor = ImageFeatureExtractor()
    img = np.random.randint(0, 255, size=(64, 64, 3), dtype=np.uint8)
    features = extractor.extract_features(img)

    manager = MLModelManager.get_instance()
    expected_feature_names = manager.feature_names
    extracted_keys = list(features.to_dict().keys())

    assert len(expected_feature_names) == 15
    assert len(extracted_keys) == 15
    assert extracted_keys == expected_feature_names, (
        f"Feature ordering mismatch!\nExtracted: {extracted_keys}\nExpected: {expected_feature_names}"
    )


def test_ml_prediction_probabilities_sum_to_one():
    """Verify that multi-class classification probabilities sum to 1.0 and match defect classes."""
    manager = MLModelManager.get_instance()
    extractor = ImageFeatureExtractor()
    img = np.random.randint(50, 200, size=(100, 100, 3), dtype=np.uint8)
    features = extractor.extract_features(img)
    vec = features.to_vector()

    primary_class, confidence, quality_score, class_probs = manager.predict(vec)

    # Must sum to 1.0 within floating point tolerance
    total_prob = sum(class_probs.values())
    assert pytest.approx(total_prob, rel=1e-2) == 1.0

    # Primary class must be one of the expected classes
    expected_classes = ["clean", "blur", "underexposure", "overexposure", "noise", "severe_degradation"]
    assert primary_class in expected_classes
    assert 0.0 <= confidence <= 1.0
    assert 0.0 <= quality_score <= 100.0


def test_ml_feature_names_json_matches_metadata():
    """Verify feature_names.json exactly matches input_features list in model_metadata.json."""
    manager = MLModelManager.get_instance()
    feature_names = manager.feature_names
    metadata = manager.metadata

    assert "input_features" in metadata
    assert metadata["input_features"] == feature_names
    assert len(feature_names) == 15
