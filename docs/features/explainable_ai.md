# Explainable AI (XAI) Engine

This document details the deterministic, mathematically grounded Explainable AI service implemented in [`ExplanationService`](file:///d:/my%20computer/destop(backup)/IITH/backend/app/services/explanation_service.py).

---

## 🏛️ Explainability Architecture

```mermaid
flowchart TD
    A[Extracted CV Features: x_i] --> C[Relative Deviation from Nominal Baseline: Delta_i]
    B[Trained Random Forest Weights: w_i] --> D[Impact Score: Impact_i = |Delta_i| * w_i * 100]
    
    C & D --> E[Ranked Contributing Factors with Plain-English Domain Translations]
    
    F[Classifier Probability Vector: p_k] & G[Regressor Continuous Quality Score: S_ML] --> H[Grounded Holistic Natural Language Synthesis]
    
    E & H --> I[Full Standardized Explanation Payload]
```

---

## 🛡️ Core Explainability Principles

1. **Zero Hallucination Guarantee**: Explanations are strictly computed from physical Computer Vision feature measurements ($\mathbf{x} \in \mathbb{R}^{15}$) and the trained model's Gini importance weights ($w_i$).
2. **Clear Conceptual Separation**:
   - **Model Confidence ($0.0 - 1.0$)**: The posterior certainty of the defect classification ($\max_k p_k$).
   - **Feature Measurement**: Physical objective quantities (e.g. Laplacian variance $= 0.76$, dark pixel ratio $= 42.1\%$).
   - **Overall Quality Score ($0 - 100$)**: Continuous regression quality rating.
3. **Domain Terminology Translation**: Translates mathematical expressions into intuitive user-facing terminology (e.g. `laplacian_variance` $\rightarrow$ "Spatial Edge Sharpness & Focus", `dark_pixel_ratio` $\rightarrow$ "Deep Shadow Underexposure Ratio").

---

## 📋 Feature Domain Mapping Table

| Feature Name | Functional Domain | User-Friendly Label | Nominal Range |
| :--- | :--- | :--- | :---: |
| `laplacian_variance` | Optical Sharpness | Spatial Edge Sharpness & Focus | $> 150.0$ |
| `tenengrad_gradient` | Micro-texture Sharpness | Fine Detail & Micro-Edge Energy | $> 1000.0$ |
| `noise_estimate` | Signal Quality | High-Frequency Noise & Sensor Grain | $< 1.5$ |
| `dark_pixel_ratio` | Shadow Exposure | Deep Shadow & Underexposure Ratio | $< 0.05$ |
| `bright_pixel_ratio` | Highlight Exposure | Blown Highlight & Overexposure Ratio | $< 0.05$ |
| `mean_brightness` | Average Illumination | Overall Scene Illumination | $90.0 - 170.0$ |
| `dynamic_range` | Tonal Depth | Usable Dynamic Tonal Range | $> 100.0$ |
| `michelson_contrast` | Dynamic Modulation | Luminance Dynamic Modulation | $> 0.35$ |
| `contrast_rms` | Contrast Variance | RMS Luminance Standard Deviation | $> 25.0$ |
| `edge_density` | Structural Geometry | Structural Detail & Contour Density | $> 0.005$ |
| `entropy` | Information Content | Shannon Information Entropy | $5.5 - 7.5$ |
| `colorfulness` | Chromatic Intensity | Chromatic Vividness (Hasler-Süsstrunk) | $> 30.0$ |
| `mean_saturation` | Color Saturation | Average Color Saturation | $0.2 - 0.8$ |
| `saturation_std` | Color Spread | Color Saturation Variance | $> 0.05$ |
| `brightness_std` | Luminance Spread | Luminance Variation | $25.0 - 75.0$ |

---

## 📄 Explanation Payload Example

```json
{
  "explanation": {
    "top_contributing_factors": [
      {
        "feature": "noise_estimate",
        "meaning": "sensor_noise",
        "user_label": "High-Frequency Noise & Sensor Grain",
        "measured_value": 0.0255,
        "reference_nominal_value": 1.2,
        "unit": "sigma",
        "importance": 0.15,
        "impact_score": 14.684,
        "direction": "suppressed",
        "user_friendly_explanation": "High-Frequency Noise & Sensor Grain is significantly lower than nominal baseline (0.03 vs 1.20), indicating clean / smooth (model weight: 15.0%)."
      },
      {
        "feature": "laplacian_variance",
        "meaning": "sharpness",
        "user_label": "Spatial Edge Sharpness & Focus",
        "measured_value": 0.7653,
        "reference_nominal_value": 250.0,
        "unit": "variance",
        "importance": 0.1371,
        "impact_score": 13.673,
        "direction": "suppressed",
        "user_friendly_explanation": "Spatial Edge Sharpness & Focus is significantly lower than nominal baseline (0.77 vs 250.00), indicating blurry / loss of focus (model weight: 13.7%)."
      }
    ],
    "summary": "The image is classified as BLUR with 100.0% confidence, resulting in a DEFECTIVE rating (Quality Score: 24.4/100). The assessment was primarily driven by High-Frequency Noise & Sensor Grain (suppressed, measured: 0.0255) and Spatial Edge Sharpness & Focus (suppressed, measured: 0.7653), which directly caused optical defocus and high-frequency edge attenuation.",
    "model_decision": {
      "primary_defect_class": "blur",
      "classification_confidence": 1.0,
      "predicted_quality_score": 24.36,
      "assigned_quality_label": "DEFECTIVE",
      "class_probabilities": {
        "blur": 1.0,
        "clean": 0.0,
        "noise": 0.0,
        "overexposure": 0.0,
        "severe_degradation": 0.0,
        "underexposure": 0.0
      }
    },
    "technical_statistics": { ... }
  }
}
```
