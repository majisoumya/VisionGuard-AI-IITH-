# Patch-Based Quality Heatmap & Problem Localization

This document details the spatial degradation localization and heatmap generation pipeline implemented in `HeatmapEngine`.

---

## ⚠️ Key Clarification: Quality Localization vs. Object Detection

> [!IMPORTANT]
> VisionGuard AI performs **patch-based visual quality degradation localization**, NOT object detection.
> - **Object Detection**: Identifies semantic object boundaries (e.g. "car", "face", "dog").
> - **Quality Heatmap Localization**: Measures spatial variations in **optical focus, signal-to-noise ratio (SNR), sensor exposure, and compression artifacts** across an image's pixel grid.

---

## 🔬 Spatial Analysis Pipeline

```mermaid
flowchart TD
    A[Input Image: H x W] --> B[Adaptive Grid Partitioning: Ny x Nx with 25% Overlap]
    B --> C[For each Patch: 15-D CV Feature Extraction]
    C --> D[ML Regressor + Classifier Local Prediction]
    D --> E[Spatial Quality Grid: Q_grid in [0, 100]]
    E --> F[Bicubic Upscaling to H x W]
    F --> G[JET Color Mapping: Red = Defect, Green/Blue = Good]
    G --> H[Alpha Blend Overlay: 0.55 Base + 0.45 Heatmap]
    H --> I[Identify Top-K Worst Quality Bounding Regions]
    I --> J[Save Heatmap Image & Return URL via REST API]
```

### 1. Spatial Grid Division
* Divides the image into an $N_y \times N_x$ spatial grid (default $8 \times 8 = 64$ patches) with 25% stride overlap to prevent boundary artifacts.
* **Safe Handling for Small Images**: Dynamically adjusts patch dimensions for low-resolution inputs ($< 64 \times 64$) without crashing or division errors.

### 2. Local Machine Learning Evaluation
For every spatial patch $(x, y, w_p, h_p)$:
1. Computes local computer vision metrics (local Laplacian variance, local gradient magnitude, local noise variance, clipping ratios).
2. Runs inference using the trained `RandomForestRegressor` and `RandomForestClassifier` to estimate local patch score $S_{\text{local}} \in [0.0, 100.0]$ and dominant local defect.

### 3. Smooth Continuous Heatmap Interpolation
1. Low-resolution quality grid $Q_{\text{grid}}$ is upscaled to full $(H, W)$ dimensions using **bicubic interpolation** (`cv2.INTER_CUBIC`).
2. Values are inverted ($100 - Q$) and mapped through OpenCV's `COLORMAP_JET` so that **severe defects and degraded regions appear bright red**, while **clean, sharp regions appear cool blue/green**.
3. Blended onto original image using alpha composition ($\alpha = 0.45$).

### 4. Problem Region Extraction
Identifies the top $K$ localized regions where quality score $< 65.0$ or dominant defects are found, extracting bounding box coordinates (`box_x`, `box_y`, `width`, `height`), local severity, and defect type.

---

## 📄 Heatmap API Payload Schema

Included directly in `POST /api/v1/analyze`:

```json
{
  "heatmap": {
    "heatmap_filename": "heatmap_327d4a352615441f88fc5af1620be68a_sample.png",
    "heatmap_url": "/api/v1/analyses/media/heatmap_327d4a352615441f88fc5af1620be68a_sample.png",
    "grid_size": "8x8",
    "min_local_score": 18.45,
    "max_local_score": 88.20,
    "average_local_score": 54.12,
    "worst_regions": [
      {
        "region_id": 1,
        "box_x": 240,
        "box_y": 120,
        "width": 64,
        "height": 64,
        "quality_score": 18.45,
        "primary_defect": "blur",
        "confidence": 0.982,
        "severity": "high"
      }
    ],
    "localization_type": "Patch-based quality localization (evaluating local sharpness, exposure, and noise gradients)"
  }
}
```

---

## 🖼️ Media Serving Endpoint

Generated heatmaps and original images are served through:
`GET /api/v1/analyses/media/{filename}`
with built-in path traversal protection and MIME type resolution.
