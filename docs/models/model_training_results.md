# Machine Learning Model Training & Evaluation Report (v2.0.0 Real-World Benchmark)

This document records the experimental results, evaluation benchmarks, and artifact specifications for the **VisionGuard AI** dual-head image quality classification and continuous scoring engine retrained on the **12,480-sample unified real-world + synthetic benchmark dataset**.

---

## 🏛️ Model Architecture & Strategy

VisionGuard AI utilizes a dual-head local AI ensemble pipeline powered by **scikit-learn**:

```mermaid
flowchart LR
    A[Input Image] --> B[OpenCV / NumPy 15-D Feature Extraction]
    B --> C[15-Dimensional Feature Vector]
    C --> D[RandomForestClassifier: 150 Trees]
    C --> E[RandomForestRegressor: 150 Trees]
    D --> F[Defect Probabilities & Quality Label]
    E --> G[Continuous Quality Score: 0.0 - 100.0]
```

1. **Defect Classification Head (`RandomForestClassifier`)**:
   - Predicts discrete primary quality categories (`clean`, `degraded`, `blur`, `underexposure`, `overexposure`, `noise`, `severe_degradation`).
   - Produces continuous class probability vectors ($\mathbf{p} \in [0, 1]^7, \sum p_i = 1.0$) for multi-defect sensitivity and Explainable AI (XAI).
2. **Continuous Quality Scoring Head (`RandomForestRegressor`)**:
   - Predicts an objective visual quality index from $0.0$ (severely corrupted) to $100.0$ (flawless pristine quality), calibrated against real human Mean Opinion Scores (MOS).
3. **Model Hyperparameters**:
   - `n_estimators`: 150 trees per head
   - `max_depth`: 16
   - `min_samples_split`: 3
   - `min_samples_leaf`: 1
   - `random_state`: 42
   - `model_version`: `v2.0.0`

---

## 🛡️ Dataset Ingestion & Zero-Leakage Splitting

* **Real-World Benchmark**: 12,000 diverse natural and synthetic images from the **BIQ2021** (Blind Image Quality) benchmark dataset.
* **Controlled Optical Synthetic Suite**: 480 multi-severity controlled optical degradation samples.
* **Total Dataset Size**: **12,480 samples**.
* **Train Partition**: 9,983 samples (80%).
* **Test Partition**: 2,497 held-out samples (20%).
* **Overlap / Leakage**: **Strictly 0.0%** overlap between train and test sets.

---

## 📊 Classification Benchmark Results (Held-Out Test Partition)

| Metric | Score | Technical Significance |
| :--- | :---: | :--- |
| **Classification Accuracy** | **65.12%** | Overall top-1 accuracy on multi-class natural scenes |
| **Balanced Accuracy** | **68.92%** | Unweighted average recall across all 7 defect categories |
| **Macro Precision** | **76.26%** | High precision minimizing false positive alarms |
| **Macro Recall** | **68.92%** | Balanced detection sensitivity |
| **Macro F1-Score** | **71.47%** | Harmonic mean reflecting robust multi-class balance |

### Per-Class Detailed Performance
```text
                    precision    recall  f1-score   support
              blur     0.9481    0.9865    0.9669        74
             clean     0.6818    0.7767    0.7262      1142
          degraded     0.5483    0.5420    0.5451       858
             noise     0.9412    0.8889    0.9143        18
      overexposure     0.7966    0.7231    0.7581        65
severe_degradation     0.6903    0.3305    0.4470       236
     underexposure     0.7317    0.5769    0.6452       104

          accuracy                         0.6512      2497
         macro avg     0.7626    0.6892    0.7147      2497
      weighted avg     0.6516    0.6512    0.6435      2497
```

### Confusion Matrix (Test Set)
```text
                    blur  clean  degraded  noise  overexposure  severe_degradation  underexposure
blur                  73      0         0      0             0                   0              1
clean                  0    887       238      0             1                  16              0
degraded               4    337       465      1            11                  19             21
noise                  0      2         0     16             0                   0              0
overexposure           0      0        18      0            47                   0              0
severe_degradation     0     73        85      0             0                  78              0
underexposure          0      2        42      0             0                   0             60
```

---

## 📈 Quality Score Regressor Performance

| Metric | Value | Technical Meaning |
| :--- | :---: | :--- |
| **$R^2$ Score** | **0.4702** | Correlation with human visual perceptual variance on wild images. |
| **Mean Absolute Error (MAE)** | **9.98 pts** | Average absolute error on the 0–100 quality score scale. |
| **Root Mean Squared Error (RMSE)** | **12.47 pts** | Variance-weighted error across complex real-world lighting. |

---

## 🧠 Feature Importance Breakdown (Gini Importance)

Ranked contribution of all 15 Computer Vision features to the Random Forest decision tree splits:

| Rank | Feature Name | Gini Importance (%) | Primary Optical Phenomenon Evaluated |
| :---: | :--- | :---: | :--- |
| 1 | `laplacian_variance` | **10.18%** | Defocus blur, lens softness, optical focal plane |
| 2 | `dark_pixel_ratio` | **9.81%** | Deep shadow clipping, underexposure, black crushing |
| 3 | `noise_estimate` | **9.40%** | Sensor ISO noise, high-frequency speckle |
| 4 | `edge_density` | **8.11%** | Structural contour density and compression blockiness |
| 5 | `bright_pixel_ratio` | **7.35%** | Highlight blowout, overexposure saturation |
| 6 | `mean_brightness` | **7.20%** | Overall scene luminance and exposure level |
| 7 | `tenengrad_gradient` | **7.14%** | Micro-edge sharpness and high-frequency textures |
| 8 | `entropy` | **6.43%** | Information density and Shannon entropy |
| 9 | `colorfulness` | **6.13%** | Hasler-Süsstrunk chromatic vividness |
| 10 | `mean_saturation` | **5.52%** | Average color saturation depth in HSV space |
| 11 | `saturation_std` | **4.93%** | Saturation variance across color channels |
| 12 | `michelson_contrast` | **4.76%** | High-frequency luminance boundary contrast |
| 13 | `dynamic_range` | **4.48%** | Tonal span between 1st and 99th percentiles |
| 14 | `brightness_std` | **4.32%** | Spatial lighting variance across the scene |
| 15 | `contrast_rms` | **4.25%** | Root-mean-square global contrast |

---

## 💾 Persisted Model Artifacts

All models are serialized and loaded via [`backend/app/ml/model_loader.py`](file:///d:/my%20computer/destop(backup)/IITH/backend/app/ml/model_loader.py):

| Artifact | File Location | Description |
| :--- | :--- | :--- |
| **Classifier** | `ml/models/quality_classifier.joblib` | Serialized 150-tree Random Forest Classifier |
| **Regressor** | `ml/models/quality_regressor.joblib` | Serialized 150-tree Random Forest Regressor |
| **Feature Schema** | `ml/models/feature_names.json` | Ordered list of 15 feature column names |
| **Model Metadata** | `ml/models/model_metadata.json` | Architecture specifications, hyperparameters, timestamps |
| **Evaluation Metrics** | `ml/evaluation/evaluation_summary.json` | Machine-readable metrics payload |
| **Confusion Matrix** | `ml/evaluation/confusion_matrix.txt` | Formatted multi-class test confusion matrix |
| **Feature Importance** | `ml/evaluation/feature_importance.txt` | Ranked feature importance list |
