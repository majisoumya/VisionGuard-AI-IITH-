# VisionGuard AI — REST API Reference

Base URL: `http://localhost:8000/api/v1`

---

## 1. System Health

### `GET /health` / `GET /api/v1/health`
Returns operational status, environment, and version.

* **Response (`200 OK`)**:
```json
{
  "status": "ok",
  "app_name": "VisionGuard AI",
  "version": "0.1.0",
  "environment": "development",
  "timestamp": "2026-08-27T18:11:56.167398Z"
}
```

---

## 2. Image Ingestion & Validation

### `POST /api/v1/analyze`
Accepts a single multipart image file (`file`) for multi-stage integrity validation and secure storage.

* **Headers**: `Content-Type: multipart/form-data`
* **Form Field**: `file` (Binary payload, JPEG / PNG / WEBP)
* **Status Codes**:
  - `200 OK`: Valid image successfully processed.
  - `400 Bad Request`: Empty, unreadable, or corrupted image.
  - `413 Request Entity Too Large`: Exceeds `MAX_UPLOAD_SIZE_MB`.
  - `415 Unsupported Media Type`: Invalid magic byte signature.

* **Response (`200 OK`)**:
```json
{
  "status": "validated",
  "message": "Image successfully verified, decoded, and queued for analysis.",
  "original_filename": "circuit_board_sample.jpg",
  "stored_filename": "f9121998b0b440f984250e936fb24224_circuit_board_sample.jpg",
  "metadata": {
    "width": 640,
    "height": 480,
    "format": "JPEG",
    "file_size": 5428,
    "channels": 3,
    "aspect_ratio": 1.3333,
    "color_mode": "RGB"
  }
}
```

---

## 3. Analysis History & Persistence

### `GET /api/v1/analyses`
Retrieves a paginated list of previous assessment records.

* **Query Parameters**:
  - `page` (int, default=1): Page index.
  - `page_size` (int, default=20, max=100): Items per page.
  - `quality_label` (string, optional): Filter by label (e.g. `Good`, `Poor`).
  - `search` (string, optional): Search by original filename.

* **Response (`200 OK`)**:
```json
{
  "total": 1,
  "page": 1,
  "page_size": 20,
  "total_pages": 1,
  "items": [
    {
      "id": "73162288-307a-4d2b-a77f-70bbe1e5e9f9",
      "original_filename": "industrial_pcb_inspection.jpg",
      "stored_filename": "a1b2c3d4-e5f6-7890-abcd-ef1234567890.jpg",
      "file_type": "image/jpeg",
      "file_size": 2458120,
      "image_width": 3840,
      "image_height": 2160,
      "quality_score": 78.2,
      "quality_label": "Fair",
      "overall_confidence": 0.89,
      "processing_time_ms": 38.6,
      "model_version": "v1.0.0",
      "issues_count": 2,
      "created_at": "2026-08-27T18:24:13.499757"
    }
  ]
}
```

---

### `GET /api/v1/analyses/{analysis_id}`
Retrieves full details of a specific analysis, including all nested issues and explainability payloads.

* **Response (`200 OK`)**:
```json
{
  "id": "73162288-307a-4d2b-a77f-70bbe1e5e9f9",
  "original_filename": "industrial_pcb_inspection.jpg",
  "stored_filename": "a1b2c3d4-e5f6-7890-abcd-ef1234567890.jpg",
  "file_type": "image/jpeg",
  "file_size": 2458120,
  "image_width": 3840,
  "image_height": 2160,
  "quality_score": 78.2,
  "quality_label": "Fair",
  "overall_confidence": 0.89,
  "processing_time_ms": 38.6,
  "model_version": "v1.0.0",
  "image_statistics": {
    "laplacian_variance": 412.8,
    "mean_brightness": 142.1,
    "contrast_rms": 54.3,
    "snr_db": 28.7
  },
  "explanation": {
    "primary_defect": "motion_blur",
    "feature_importance": {
      "laplacian_variance": 0.45,
      "high_frequency_energy": 0.32,
      "edge_density": 0.23
    }
  },
  "created_at": "2026-08-27T18:24:13.499757",
  "issues": [
    {
      "id": "b6bb3f28-1699-418b-a190-cc4f197a0e5e",
      "analysis_id": "73162288-307a-4d2b-a77f-70bbe1e5e9f9",
      "issue_type": "motion_blur",
      "severity": "medium",
      "confidence": 0.86,
      "score_or_measurement": 412.8,
      "description": "Moderate motion blur detected reducing fine edge contrast.",
      "created_at": "2026-08-27T18:24:13.503019"
    }
  ]
}
```

---

### `DELETE /api/v1/analyses/{analysis_id}`
Deletes an analysis record and cascades deletion to all related detected issues.

* **Status Codes**:
  - `204 No Content`: Successful deletion.
  - `404 Not Found`: Record not found.
