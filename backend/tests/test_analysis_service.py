import io
import cv2
import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def encode_image(img_arr: np.ndarray, format_name="PNG") -> io.BytesIO:
    """Encodes a numpy image into a BytesIO stream."""
    buf = io.BytesIO()
    if img_arr.ndim == 2:
        pil_img = Image.fromarray(img_arr, mode="L")
    elif img_arr.shape[2] == 3:
        # OpenCV BGR -> RGB
        pil_img = Image.fromarray(cv2.cvtColor(img_arr, cv2.COLOR_BGR2RGB))
    else:
        pil_img = Image.fromarray(img_arr)
    
    pil_img.save(buf, format=format_name)
    buf.seek(0)
    return buf


from ml.training.synthetic_sources import SyntheticSourceGenerator


def create_base_clean_image(size=(300, 300)) -> np.ndarray:
    """Generates a sharp, clean image with rich textures and balanced illumination."""
    return SyntheticSourceGenerator.generate_landscape_pattern(size=size, seed=42)


def test_analyze_clean_image():
    """Verify that a clean, sharp image receives ACCEPTABLE rating."""
    clean_arr = create_base_clean_image()
    buf = encode_image(clean_arr, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("clean_sample.png", buf, "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["quality_label"] == "ACCEPTABLE"
    assert data["quality_score"] >= 40.0
    assert data["overall_confidence"] > 0.4
    assert "statistics" in data
    assert "explanation" in data
    assert data["statistics"]["laplacian_variance"] > 100.0
    assert data["processing_time_ms"] > 0
    assert "timing_breakdown" in data


def test_analyze_blurry_image():
    """Verify that a blurred image triggers blur defect detection and lower quality score."""
    clean_arr = create_base_clean_image()
    blurred_arr = cv2.GaussianBlur(clean_arr, (25, 25), sigmaX=10.0)
    buf = encode_image(blurred_arr, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("blurred_sample.png", buf, "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["quality_label"] in ("DEGRADED", "DEFECTIVE")
    assert data["quality_score"] < 70.0
    
    issue_types = [iss["type"] for iss in data["issues"]]
    assert "blur" in issue_types

    # Check blur issue details
    blur_issue = next(iss for iss in data["issues"] if iss["type"] == "blur")
    assert blur_issue["severity"] in ("medium", "high")
    assert blur_issue["confidence"] > 0.3
    assert "blur" in data["explanation"]["summary"].lower() or "blur" in data["explanation"]["model_decision"]["primary_defect_class"].lower()


def test_analyze_underexposed_image():
    """Verify that an underexposed dark image triggers underexposure defect detection."""
    clean_arr = create_base_clean_image()
    dark_arr = (clean_arr.astype(np.float32) * 0.15).astype(np.uint8)
    buf = encode_image(dark_arr, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("underexposed_sample.png", buf, "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["quality_label"] in ("DEGRADED", "DEFECTIVE")
    issue_types = [iss["type"] for iss in data["issues"]]
    assert "underexposure" in issue_types

    dark_issue = next(iss for iss in data["issues"] if iss["type"] == "underexposure")
    assert dark_issue["confidence"] > 0.20


def test_analyze_overexposed_image():
    """Verify that an overexposed bright image triggers overexposure defect detection."""
    clean_arr = create_base_clean_image()
    bright_arr = np.clip(clean_arr.astype(np.float32) * 2.2 + 80, 0, 255).astype(np.uint8)
    buf = encode_image(bright_arr, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("overexposed_sample.png", buf, "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["quality_label"] in ("DEGRADED", "DEFECTIVE")
    issue_types = [iss["type"] for iss in data["issues"]]
    assert "overexposure" in issue_types


def test_analyze_noisy_image():
    """Verify that a noisy image triggers noise defect detection."""
    clean_arr = create_base_clean_image()
    noise = np.random.normal(0, 45, clean_arr.shape).astype(np.float32)
    noisy_arr = np.clip(clean_arr.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    buf = encode_image(noisy_arr, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("noisy_sample.png", buf, "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["quality_label"] in ("DEGRADED", "DEFECTIVE")
    issue_types = [iss["type"] for iss in data["issues"]]
    assert "noise" in issue_types


def test_analysis_persistence_in_database():
    """Verify that analyzed image is automatically persisted and retrievable via GET /api/v1/analyses/{id}."""
    clean_arr = create_base_clean_image()
    buf = encode_image(clean_arr, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("persisted_test.png", buf, "image/png")}
    )

    assert response.status_code == 200
    data = response.json()
    record_id = data["id"]
    assert record_id is not None

    # Fetch from history endpoint
    get_resp = client.get(f"/api/v1/analyses/{record_id}")
    assert get_resp.status_code == 200
    history_data = get_resp.json()
    assert history_data["id"] == record_id
    assert history_data["original_filename"] == "persisted_test.png"
    assert history_data["quality_label"] == data["quality_label"]
