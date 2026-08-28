import io
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def create_test_image(format_name: str, size=(200, 150), mode="RGB", color="red") -> io.BytesIO:
    """Helper to generate an in-memory valid test image byte stream."""
    buf = io.BytesIO()
    img = Image.new(mode, size, color=color)
    img.save(buf, format=format_name)
    buf.seek(0)
    return buf


def test_upload_valid_jpeg():
    """Test uploading a genuine, valid JPEG image through the analysis pipeline."""
    img_buf = create_test_image("JPEG", size=(300, 200), color="blue")
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("test_sample.jpg", img_buf, "image/jpeg")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["original_filename"] == "test_sample.jpg"
    assert "stored_filename" in data
    assert "quality_score" in data
    assert data["quality_label"] in ("ACCEPTABLE", "DEGRADED", "DEFECTIVE")
    assert "statistics" in data
    assert "explanation" in data
    assert data["statistics"]["mean_brightness"] >= 0


def test_upload_valid_png():
    """Test uploading a genuine, valid PNG image with alpha channel."""
    img_buf = create_test_image("PNG", size=(400, 300), mode="RGBA", color="green")
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("transparent_sample.png", img_buf, "image/png")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["original_filename"] == "transparent_sample.png"
    assert "quality_score" in data
    assert "statistics" in data


def test_upload_valid_webp():
    """Test uploading a genuine, valid WEBP image."""
    img_buf = create_test_image("WEBP", size=(180, 120), mode="RGB", color="yellow")
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("sample.webp", img_buf, "image/webp")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["original_filename"] == "sample.webp"
    assert "quality_score" in data
    assert "statistics" in data


def test_upload_invalid_file_disguised_as_jpg():
    """Test uploading a text file renamed to .jpg (fails magic byte check)."""
    fake_content = io.BytesIO(b"This is just plain text content masquerading as a JPEG image.")
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("malicious.jpg", fake_content, "image/jpeg")}
    )
    
    assert response.status_code == 415
    data = response.json()
    assert "Unsupported or invalid file signature" in data["detail"]


def test_upload_corrupted_image():
    """Test uploading an image with valid JPEG header but truncated/corrupted body."""
    corrupt_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00" + b"\x00" * 30
    corrupt_buf = io.BytesIO(corrupt_bytes)
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("broken.jpg", corrupt_buf, "image/jpeg")}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "corrupted" in data["detail"].lower() or "unreadable" in data["detail"].lower()


def test_upload_unsupported_format_gif():
    """Test uploading an image in an unsupported format (e.g. GIF)."""
    gif_buf = create_test_image("GIF", size=(50, 50))
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("animation.gif", gif_buf, "image/gif")}
    )
    
    assert response.status_code == 415
    data = response.json()
    assert "Unsupported" in data["detail"]


def test_upload_empty_file():
    """Test uploading a 0-byte empty file."""
    empty_buf = io.BytesIO(b"")
    
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("empty.jpg", empty_buf, "image/jpeg")}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "empty (0 bytes)" in data["detail"]
