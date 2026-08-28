# VisionGuard AI - Machine Learning Pipeline

This directory contains the training pipelines, feature extraction models, dataset preparation scripts, and evaluation benchmarks for local AI-based quality assessment and defect detection.

## Structure

- `training/`: Training scripts and hyperparameter tuning pipelines for scikit-learn models (Random Forest, Gradient Boosting, SVM).
- `models/`: Exported model artifacts (e.g. `.joblib`, `.json` metadata).
- `datasets/`: Synthetic and curated dataset generation scripts and cached features.
- `evaluation/`: Model evaluation, cross-validation metrics, confusion matrices, and explainability benchmarks (SHAP / feature importance).

*Note: All model inference runs strictly locally with zero external API dependencies.*
