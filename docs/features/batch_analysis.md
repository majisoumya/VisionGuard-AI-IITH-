# Batch Image Analysis Engine

This document details the batch image assessment architecture, per-file fault isolation, aggregated reporting, and performance limits.

---

## 🏛️ Batch Processing Architecture

```mermaid
flowchart TD
    A[Multipart Multi-File Upload: List of Files] --> B[Batch Size & Total Memory Validation]
    B --> C[Per-File Isolation Loop]
    
    subgraph PerFilePipeline [Independent Per-File Pipeline]
        C --> D1[File 1: Validation -> Feature Extraction -> ML Inference -> Heatmap -> DB Save]
        C --> D2[File 2: Validation Failed -> Capture 415 / 400 Error]
        C --> D3[File N: Validation -> Feature Extraction -> ML Inference -> Heatmap -> DB Save]
    end
    
    D1 --> E[Accumulate Success Record & Score]
    D2 --> F[Accumulate Failure Error Payload]
    D3 --> E
    
    E & F --> G[Compute Aggregated Metrics: Total, Acceptable, Degraded, Defective, Avg Score]
    G --> H[Return BatchAnalysisResponse JSON]
```

---

## 🛡️ Fault Tolerance & Isolation

* **Independent Failure Handling**: A corrupted file, unsupported media format, or oversized payload for a single image **never terminates or corrupts the rest of the batch**.
* **Database Transactions**: Successful images are persisted individually to Supabase/SQLite; errors are captured and returned in the `items` array with explicit HTTP status codes (`400`, `415`, etc.).

---

## ⚙️ Configurable Limits (Environment Variables)

| Variable | Default | Purpose |
| :--- | :---: | :--- |
| `MAX_BATCH_SIZE` | `20` | Maximum number of images allowed per batch request. |
| `MAX_BATCH_TOTAL_SIZE_MB` | `100` | Maximum combined file payload size allowed. |
| `MAX_UPLOAD_SIZE_MB` | `25` | Per-file size threshold. |

---

## 📄 API Specification: `POST /api/v1/analyze/batch`

### Request
* `Content-Type: multipart/form-data`
* Parameter: `files` (repeated list of image files)
* Query Parameter: `generate_heatmaps` (boolean, default: `true`)

### Sample Response
```json
{
  "summary": {
    "total_files": 3,
    "successful_analyses": 2,
    "failed_analyses": 1,
    "acceptable_count": 1,
    "degraded_count": 0,
    "defective_count": 1,
    "average_quality_score": 54.46,
    "total_processing_time_ms": 659.6
  },
  "items": [
    {
      "original_filename": "batch_clean.png",
      "status": "success",
      "result": {
        "id": "270ad5fa-c309-42b7-a36c-94aa5ef06277",
        "original_filename": "batch_clean.png",
        "quality_score": 73.1,
        "quality_label": "ACCEPTABLE",
        "overall_confidence": 0.774,
        "issues": [],
        "heatmap": { ... },
        "processing_time_ms": 368.2
      },
      "error": null,
      "status_code": 200
    },
    {
      "original_filename": "batch_blur.png",
      "status": "success",
      "result": {
        "id": "2d74471c-062c-4437-867f-cb2c56173967",
        "original_filename": "batch_blur.png",
        "quality_score": 35.81,
        "quality_label": "DEFECTIVE",
        "overall_confidence": 0.968,
        "issues": [
          {
            "type": "blur",
            "severity": "high",
            "confidence": 0.968,
            "measurement": 0.9736
          }
        ],
        "heatmap": { ... },
        "processing_time_ms": 291.4
      },
      "error": null,
      "status_code": 200
    },
    {
      "original_filename": "batch_corrupt.jpg",
      "status": "failed",
      "result": null,
      "error": "Unsupported or invalid file signature. Only genuine JPEG, PNG, and WEBP images are accepted.",
      "status_code": 415
    }
  ]
}
```
