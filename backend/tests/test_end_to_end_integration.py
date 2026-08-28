import io
import cv2
import numpy as np
import pytest
from PIL import Image


def create_test_jpeg_bytes() -> bytes:
    """Helper to generate valid in-memory JPEG bytes."""
    img = np.zeros((120, 120, 3), dtype=np.uint8)
    cv2.circle(img, (60, 60), 40, (0, 255, 128), -1)
    cv2.putText(img, "TEST", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def test_full_pipeline_upload_analysis_persistence_and_deletion(test_client):
    """
    End-to-end integration test:
    1. Upload valid image to POST /api/v1/analyze
    2. Verify analysis results, metrics, and heatmap
    3. Query GET /api/v1/analyses to confirm persistence
    4. Query GET /api/v1/analyses/{id} to verify full detail retrieval
    5. Delete record via DELETE /api/v1/analyses/{id}
    6. Confirm record is deleted with 404 response
    """
    image_bytes = create_test_jpeg_bytes()

    # Step 1: Analyze Image
    files = {"file": ("integration_test.jpg", image_bytes, "image/jpeg")}
    analyze_resp = test_client.post("/api/v1/analyze", files=files)

    assert analyze_resp.status_code == 200, analyze_resp.text
    data = analyze_resp.json()

    assert data["original_filename"] == "integration_test.jpg"
    assert "quality_score" in data
    assert 0.0 <= data["quality_score"] <= 100.0
    assert data["quality_label"] in ["ACCEPTABLE", "DEGRADED", "DEFECTIVE"]
    assert "explanation" in data
    assert "statistics" in data
    assert "heatmap" in data
    assert data["heatmap"]["heatmap_url"].startswith("/api/v1/analyses/media/")

    analysis_id = data.get("id")
    assert analysis_id is not None

    # Step 2: Retrieve from History
    list_resp = test_client.get("/api/v1/analyses?page=1&page_size=10")
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert list_data["total"] >= 1
    found = any(item["id"] == analysis_id for item in list_data["items"])
    assert found is True

    # Step 3: Retrieve full detail
    detail_resp = test_client.get(f"/api/v1/analyses/{analysis_id}")
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    assert detail_data["id"] == analysis_id
    assert pytest.approx(detail_data["quality_score"], rel=1e-2) == data["quality_score"]

    # Step 4: Delete the record (HTTP 204 No Content)
    del_resp = test_client.delete(f"/api/v1/analyses/{analysis_id}")
    assert del_resp.status_code in [200, 204]

    # Step 5: Confirm record is gone
    not_found_resp = test_client.get(f"/api/v1/analyses/{analysis_id}")
    assert not_found_resp.status_code == 404
