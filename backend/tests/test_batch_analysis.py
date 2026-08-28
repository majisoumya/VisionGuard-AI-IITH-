import io
import cv2
import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import get_settings
from ml.training.synthetic_sources import SyntheticSourceGenerator

client = TestClient(app)


def encode_image(img_arr: np.ndarray, format_name="PNG") -> bytes:
    """Encodes a numpy image into bytes."""
    buf = io.BytesIO()
    if img_arr.ndim == 2:
        pil_img = Image.fromarray(img_arr, mode="L")
    elif img_arr.shape[2] == 3:
        pil_img = Image.fromarray(cv2.cvtColor(img_arr, cv2.COLOR_BGR2RGB))
    else:
        pil_img = Image.fromarray(img_arr)
    
    pil_img.save(buf, format=format_name)
    return buf.getvalue()


def test_batch_mixed_success_and_failure():
    """Verify that batch processing handles mixed valid and invalid files without crashing."""
    # 1. Valid clean image
    clean_img = SyntheticSourceGenerator.generate_landscape_pattern((300, 300), 42)
    clean_bytes = encode_image(clean_img, "PNG")

    # 2. Valid blurry image
    blur_img = cv2.GaussianBlur(clean_img, (25, 25), 10.0)
    blur_bytes = encode_image(blur_img, "PNG")

    # 3. Invalid disguised text file
    fake_bytes = b"Plain text masquerading as JPEG image file"

    # 4. Corrupted JPEG with truncated data
    corrupt_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00" + b"\x00" * 30

    files = [
        ("files", ("image_1_clean.png", clean_bytes, "image/png")),
        ("files", ("image_2_blur.png", blur_bytes, "image/png")),
        ("files", ("image_3_fake.jpg", fake_bytes, "image/jpeg")),
        ("files", ("image_4_corrupt.jpg", corrupt_bytes, "image/jpeg")),
    ]

    response = client.post("/api/v1/analyze/batch", files=files)
    assert response.status_code == 200
    data = response.json()

    summary = data["summary"]
    assert summary["total_files"] == 4
    assert summary["successful_analyses"] == 2
    assert summary["failed_analyses"] == 2
    assert summary["average_quality_score"] > 0
    assert summary["total_processing_time_ms"] > 0

    items = data["items"]
    assert len(items) == 4

    # Check item 1 (Clean)
    assert items[0]["original_filename"] == "image_1_clean.png"
    assert items[0]["status"] == "success"
    assert items[0]["result"]["quality_label"] == "ACCEPTABLE"

    # Check item 2 (Blur)
    assert items[1]["original_filename"] == "image_2_blur.png"
    assert items[1]["status"] == "success"
    assert items[1]["result"]["quality_label"] in ("DEGRADED", "DEFECTIVE")

    # Check item 3 (Fake)
    assert items[2]["original_filename"] == "image_3_fake.jpg"
    assert items[2]["status"] == "failed"
    assert items[2]["status_code"] == 415

    # Check item 4 (Corrupt)
    assert items[3]["original_filename"] == "image_4_corrupt.jpg"
    assert items[3]["status"] == "failed"
    assert items[3]["status_code"] == 400


def test_batch_all_valid_files():
    """Verify batch processing when all files are valid."""
    img1 = SyntheticSourceGenerator.generate_landscape_pattern((250, 250), 101)
    img2 = SyntheticSourceGenerator.generate_circuit_pattern((250, 250), 102)

    files = [
        ("files", ("scene_1.png", encode_image(img1, "PNG"), "image/png")),
        ("files", ("circuit_2.png", encode_image(img2, "PNG"), "image/png")),
    ]

    response = client.post("/api/v1/analyze/batch", files=files)
    assert response.status_code == 200
    data = response.json()

    assert data["summary"]["total_files"] == 2
    assert data["summary"]["successful_analyses"] == 2
    assert data["summary"]["failed_analyses"] == 0
    assert all(item["status"] == "success" for item in data["items"])


def test_batch_persistence_verification():
    """Verify that successful batch analysis records are persisted and queryable."""
    img = SyntheticSourceGenerator.generate_landscape_pattern((200, 200), 202)
    files = [
        ("files", ("batch_persist_1.png", encode_image(img, "PNG"), "image/png")),
    ]

    response = client.post("/api/v1/analyze/batch", files=files)
    assert response.status_code == 200
    data = response.json()

    record_id = data["items"][0]["result"]["id"]
    assert record_id is not None

    get_resp = client.get(f"/api/v1/analyses/{record_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["original_filename"] == "batch_persist_1.png"
