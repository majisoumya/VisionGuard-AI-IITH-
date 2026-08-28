import io
import cv2
import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app
from app.ml.feature_extractor import ImageFeatureExtractor
from app.services.explanation_service import ExplanationService, NOMINAL_BASELINES
from ml.training.synthetic_sources import SyntheticSourceGenerator

client = TestClient(app)


def test_explanation_grounded_in_measurements():
    """Verify that all explanation factors strictly match extracted numerical measurements."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((300, 300), 42)
    features = ImageFeatureExtractor.extract_features(img)
    feat_dict = features.to_dict()

    class_probs = {"clean": 0.92, "blur": 0.02, "noise": 0.02, "overexposure": 0.02, "underexposure": 0.01, "severe_degradation": 0.01}
    importances = {"laplacian_variance": 0.15, "noise_estimate": 0.15, "dark_pixel_ratio": 0.10}

    report = ExplanationService.explain_decision(
        features=features,
        primary_class="clean",
        class_probabilities=class_probs,
        quality_score=88.5,
        quality_label="ACCEPTABLE",
        feature_importances=importances
    )

    assert "top_contributing_factors" in report
    assert "summary" in report
    assert "technical_statistics" in report
    assert "model_decision" in report

    # Verify that every factor's measured_value equals the actual feature value
    for factor in report["top_contributing_factors"]:
        feat_name = factor["feature"]
        assert feat_name in feat_dict
        assert np.isclose(factor["measured_value"], feat_dict[feat_name], atol=1e-3)
        assert factor["meaning"] in [meta["meaning"] for meta in NOMINAL_BASELINES.values()]
        assert factor["user_label"] != ""
        assert factor["user_friendly_explanation"] != ""


def test_explanation_distinguishes_confidence_score_and_metrics():
    """Verify distinct separation between model confidence, quality score, and physical feature measurements."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((300, 300), 42)
    features = ImageFeatureExtractor.extract_features(img)

    class_probs = {"clean": 0.85, "blur": 0.15}
    importances = {"laplacian_variance": 0.20}

    report = ExplanationService.explain_decision(
        features=features,
        primary_class="clean",
        class_probabilities=class_probs,
        quality_score=82.0,
        quality_label="ACCEPTABLE",
        feature_importances=importances
    )

    decision = report["model_decision"]
    # Model confidence (probability of predicted class)
    assert decision["classification_confidence"] == 0.85
    # Overall continuous quality rating (0-100)
    assert decision["predicted_quality_score"] == 82.0
    assert decision["assigned_quality_label"] == "ACCEPTABLE"
    # Physical feature measurements
    assert np.isclose(report["technical_statistics"]["mean_brightness"], features.mean_brightness, atol=1e-4)


def test_blur_explanation_mentions_sharpness_suppression():
    """Verify that a blurry image explanation accurately highlights suppressed sharpness."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((300, 300), 42)
    blurred = cv2.GaussianBlur(img, (29, 29), 12.0)
    features = ImageFeatureExtractor.extract_features(blurred)

    class_probs = {"blur": 0.99, "clean": 0.01}
    importances = {"laplacian_variance": 0.18, "tenengrad_gradient": 0.12, "noise_estimate": 0.15}

    report = ExplanationService.explain_decision(
        features=features,
        primary_class="blur",
        class_probabilities=class_probs,
        quality_score=22.0,
        quality_label="DEFECTIVE",
        feature_importances=importances
    )

    top_feats = [f["feature"] for f in report["top_contributing_factors"]]
    assert "laplacian_variance" in top_feats or "tenengrad_gradient" in top_feats or "noise_estimate" in top_feats

    laplacian_factor = next((f for f in report["top_contributing_factors"] if f["feature"] == "laplacian_variance"), None)
    if laplacian_factor:
        assert laplacian_factor["direction"] == "suppressed"
        assert "Spatial Edge Sharpness" in laplacian_factor["user_label"]
        assert "significantly lower" in laplacian_factor["user_friendly_explanation"]


def test_underexposure_explanation_mentions_shadows():
    """Verify that an underexposed dark image explanation highlights shadow clipping."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((300, 300), 42)
    dark = (img.astype(np.float32) * 0.10).astype(np.uint8)
    features = ImageFeatureExtractor.extract_features(dark)

    class_probs = {"underexposure": 0.95, "clean": 0.05}
    importances = {"dark_pixel_ratio": 0.20, "mean_brightness": 0.15}

    report = ExplanationService.explain_decision(
        features=features,
        primary_class="underexposure",
        class_probabilities=class_probs,
        quality_score=25.0,
        quality_label="DEFECTIVE",
        feature_importances=importances
    )

    top_feats = [f["feature"] for f in report["top_contributing_factors"]]
    assert "dark_pixel_ratio" in top_feats or "mean_brightness" in top_feats

    dark_factor = next((f for f in report["top_contributing_factors"] if f["feature"] == "dark_pixel_ratio"), None)
    if dark_factor:
        assert dark_factor["direction"] == "elevated"
        assert "Shadow" in dark_factor["user_label"]


def test_end_to_end_explanation_in_api_response():
    """Verify that POST /api/v1/analyze includes full XAI explanation structure in response."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((250, 250), 42)
    buf = io.BytesIO()
    Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).save(buf, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("explain_sample.png", buf.getvalue(), "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert "explanation" in data
    expl = data["explanation"]
    assert "top_contributing_factors" in expl
    assert len(expl["top_contributing_factors"]) > 0
    assert "summary" in expl
    assert "technical_statistics" in expl
    assert expl["top_contributing_factors"][0]["meaning"] != ""
