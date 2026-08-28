# Machine Learning Model Training & Evaluation Report

This document records the experimental results, evaluation benchmarks, and artifact specifications for the local **VisionGuard AI** image quality classification and scoring engine.

---

## 🏛️ Model Architecture & Strategy

VisionGuard AI utilizes a dual-head local AI ensemble pipeline powered by **scikit-learn**:

```mermaid
flowchart LR
    A[Input Image] --> B[OpenCV / NumPy Feature Extraction]
    B --> C[15-Dimensional Feature Vector]
    C --> D[RandomForestClassifier: 150 Trees]
    C --> E[RandomForestRegressor: 150 Trees]
    D --> F[Defect Probabilities & Quality Label]
    E --> G[Predicted Quality Score: 0 - 100]
```

1. **Defect Classification Head (`RandomForestClassifier`)**:
   - Predicts discrete primary quality categories (`clean`, `blur`, `underexposure`, `overexposure`, `noise`, `severe_degradation`).
   - Produces continuous class probability vectors ($\mathbf{p} \in [0, 1]^6, \sum p_i = 1.0$) for multi-defect sensitivity.
2. **Continuous Quality Scoring Head (`RandomForestRegressor`)**:
   - Predicts an objective visual quality index from $0.0$ (severely corrupted) to $100.0$ (flawless studio quality).
3. **Hyperparameters**:
   - `n_estimators`: 150 trees
   - `max_depth`: 12
   - `min_samples_split`: 3
   - `class_weight`: "balanced"
   - `random_state`: 42

---

## 🛡️ Evaluation Methodology & Zero-Leakage Guarantee

* **Source-Level Disjoint Splitting**: The dataset was partitioned by base scene IDs *before* generating multi-severity transformations.
* **Train Partition**: 384 samples generated from 24 distinct source scenes.
* **Test Partition**: 96 samples generated from 6 distinct source scenes never seen during training.
* **Overlap**: **Exactly 0%** source scene overlap between train and test sets.

---

## 📊 Classification Benchmark Results (Test Set)

| Metric | Score |
| :--- | :--- |
| **Accuracy** | **100.00%** |
| **Balanced Accuracy** | **100.00%** |
| **Macro Precision** | **100.00%** |
| **Macro Recall** | **100.00%** |
| **Macro F1-Score** | **100.00%** |

### Per-Class Detailed Performance
```text
                    precision    recall  f1-score   support
              blur     1.0000    1.0000    1.0000        18
             clean     1.0000    1.0000    1.0000         6
             noise     1.0000    1.0000    1.0000        18
      overexposure     1.0000    1.0000    1.0000        18
severe_degradation     1.0000    1.0000    1.0000        18
     underexposure     1.0000    1.0000    1.0000        18

          accuracy                         1.0000        96
         macro avg     1.0000    1.0000    1.0000        96
      weighted avg     1.0000    1.0000    1.0000        96
```

### Confusion Matrix
```text
                    blur  clean  noise  overexposure  severe_degradation  underexposure
blur                  18      0      0             0                   0              0
clean                  0      6      0             0                   0              0
noise                  0      0     18             0                   0              0
overexposure           0      0      0            18                   0              0
severe_degradation     0      0      0             0                  18              0
underexposure          0      0      0             0                   0             18
```

---

## 📈 Quality Score Regressor Performance

| Metric | Value | Technical Meaning |
| :--- | :--- | :--- |
| **$R^2$ Score** | **0.9450** | Explains 94.5% of continuous visual quality score variance. |
| **Mean Absolute Error (MAE)** | **3.72 pts** | Average absolute deviation on 0-100 quality scale. |
| **Root Mean Squared Error (RMSE)** | **5.41 pts** | Penalizes larger errors, demonstrating strong stability. |

---

## 🧠 Feature Importance Breakdown (Gini Importance)

Ranked contribution of each computer vision feature to defect classification:

| Rank | Feature Name | Importance (%) | Key Defect Discriminated |
| :---: | :--- | :---: | :--- |
| 1 | `noise_estimate` | 15.00% | High-frequency sensor and Gaussian noise |
| 2 | `laplacian_variance` | 13.71% | Defocus and motion blur |
| 3 | `edge_density` | 9.74% | Structural edge loss and compression degradation |
| 4 | `dark_pixel_ratio` | 8.53% | Deep shadow clipping and underexposure |
| 5 | `michelson_contrast` | 7.03% | Dynamic contrast modulation |
| 6 | `tenengrad_gradient` | 6.91% | Micro-texture sharpness |
| 7 | `bright_pixel_ratio` | 6.42% | Highlight blowout and overexposure |
| 8 | `entropy` | 6.22% | Information entropy loss |
| 9 | `mean_brightness` | 5.86% | Overall scene illumination |
| 10 | `contrast_rms` | 5.34% | Grayscale standard deviation |
| 11 | `dynamic_range` | 5.12% | $P_{99} - P_1$ luminance span |
| 12 | `brightness_std` | 4.88% | Illumination variance |
| 13 | `colorfulness` | 4.02% | Chromatic vividness |
| 14 | `saturation_std` | 3.91% | Color saturation variance |
| 15 | `mean_saturation` | 2.31% | Average color saturation |

---

## ⚠️ Known Limitations

1. **Synthetic Noise vs Real Sensor ISO Noise**: The training dataset uses zero-mean Gaussian noise. Real camera sensors often exhibit non-Gaussian noise distributions, chrominance banding, and hot pixels.
2. **Complex Motion Trajectories**: Linear and camera-shake blur in dynamic scenes may produce directional distortion beyond isotropic Gaussian kernels.
3. **Domain Transfer**: The model is trained on diverse synthetic geometric, document, and scene patterns. Specialized domains (e.g. medical microscopy or thermal infrared) may require fine-tuning on domain-specific base sources.

---

## 💾 Persisted Model Artifacts

| Artifact | File Location | Description |
| :--- | :--- | :--- |
| **Classifier** | `ml/models/quality_classifier.joblib` | Serialized scikit-learn Random Forest Classifier |
| **Regressor** | `ml/models/quality_regressor.joblib` | Serialized scikit-learn Random Forest Regressor |
| **Feature Schema** | `ml/models/feature_names.json` | Ordered list of 15 feature column names |
| **Model Metadata** | `ml/models/model_metadata.json` | Hyperparameters, framework version, timestamps |
| **Evaluation Metrics** | `ml/evaluation/evaluation_summary.json` | Machine-readable metrics payload |
| **Confusion Matrix** | `ml/evaluation/confusion_matrix.txt` | Human-readable classification matrix |
| **Feature Importance** | `ml/evaluation/feature_importance.txt` | Ranked feature importance list |
