import io
import cv2
import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app
from app.ml.heatmap_engine import HeatmapEngine
from ml.training.synthetic_sources import SyntheticSourceGenerator

client = TestClient(app)


def test_spatial_quality_grid_standard():
    """Verify that spatial quality grid is properly computed on standard resolution image."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((400, 400), 42)
    quality_grid, patch_details = HeatmapEngine.analyze_spatial_quality(img, grid_divisions=6)

    assert quality_grid.ndim == 2
    assert quality_grid.shape[0] > 0
    assert quality_grid.shape[1] > 0
    assert len(patch_details) == quality_grid.size
    assert all(0.0 <= p["quality_score"] <= 100.0 for p in patch_details)


def test_small_image_safe_handling():
    """Verify that small images below standard patch sizes are handled safely without crash."""
    small_img = np.random.randint(50, 200, (32, 32, 3), dtype=np.uint8)
    quality_grid, patch_details = HeatmapEngine.analyze_spatial_quality(small_img)

    assert quality_grid.ndim == 2
    assert quality_grid.size >= 1
    assert len(patch_details) >= 1


def test_localized_blur_detection():
    """Verify that localized blur on the right side is accurately detected with lower scores on the right."""
    base_img = SyntheticSourceGenerator.generate_circuit_pattern((400, 400), 101)
    h, w = base_img.shape[:2]
    
    # Left half: sharp; Right half: blurred
    composite = base_img.copy()
    blurred_half = cv2.GaussianBlur(base_img[:, w//2:], (25, 25), 10.0)
    composite[:, w//2:] = blurred_half

    quality_grid, patch_details = HeatmapEngine.analyze_spatial_quality(composite, grid_divisions=8)

    # Average left patches vs right patches
    left_scores = [p["quality_score"] for p in patch_details if p["x"] + p["width"] <= w // 2]
    right_scores = [p["quality_score"] for p in patch_details if p["x"] >= w // 2]

    avg_left = np.mean(left_scores)
    avg_right = np.mean(right_scores)

    # Left half should score significantly higher than blurred right half (> 20 pts difference)
    assert avg_left > avg_right + 20.0

    # Identified worst regions must have valid metrics and structure
    worst = HeatmapEngine.identify_worst_regions(patch_details, top_k=2)
    assert len(worst) > 0
    assert all("box_x" in r and "quality_score" in r and "severity" in r for r in worst)


def test_heatmap_overlay_generation():
    """Verify overlay blending and output dimensions."""
    img = np.full((200, 250, 3), 128, dtype=np.uint8)
    grid = np.array([[80.0, 90.0], [30.0, 40.0]], dtype=np.float32)

    overlay, raw_heat = HeatmapEngine.generate_heatmap_overlay(img, grid, alpha=0.5)

    assert overlay.shape == (200, 250, 3)
    assert raw_heat.shape == (200, 250, 3)
    assert overlay.dtype == np.uint8


def test_end_to_end_heatmap_api():
    """Verify that POST /api/v1/analyze generates heatmap and GET /media/{file} serves it."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((300, 300), 42)
    buf = io.BytesIO()
    Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).save(buf, "PNG")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("spatial_test.png", buf.getvalue(), "image/png")}
    )

    assert response.status_code == 200
    data = response.json()

    assert "heatmap" in data
    assert data["heatmap"] is not None
    heatmap_info = data["heatmap"]
    assert "heatmap_filename" in heatmap_info
    assert "heatmap_url" in heatmap_info
    assert "min_local_score" in heatmap_info
    assert "max_local_score" in heatmap_info

    # Fetch heatmap media
    media_url = heatmap_info["heatmap_url"]
    media_resp = client.get(media_url)
    assert media_resp.status_code == 200
    assert media_resp.headers["content-type"] in ("image/jpeg", "image/png")
    assert len(media_resp.content) > 100
