# VisionGuard AI — Technical Documentation

Welcome to the VisionGuard AI technical documentation repository.

---

## 📚 Documentation Index

- [**Testing, QA & Model Limitations**](file:///d:/my%20computer/destop(backup)/IITH/docs/testing/testing_and_qa.md): Complete automated test suite report (51/51 tests), quality assurance protocols, edge case verifications, potential failure scenarios, and AI model limitations.
- [**Docker Deployment & Containerization**](file:///d:/my%20computer/destop(backup)/IITH/docs/deployment/docker_deployment.md): Complete guide for running the application in production containers with Docker Compose, volume mounts, and healthchecks.
- [**AWS EC2 Production Deployment Guide**](file:///d:/my%20computer/destop(backup)/IITH/docs/deployment/aws_ec2_deployment.md): Complete guide for deploying to AWS EC2 using `docker-compose.yml`, `.env`, persistent volumes, and Docker Hub.
- [**Google Cloud Platform (GCP) & Docker Hub Deployment**](file:///d:/my%20computer/destop(backup)/IITH/docs/deployment/gcp_docker_hub_deployment.md): Step-by-step guide to build frontend and backend images locally, push to Docker Hub, and deploy with HTTPS to GCP Cloud Run.
- [**Feature Extraction Engine**](file:///d:/my%20computer/destop(backup)/IITH/docs/features/feature_extraction.md): Deep dive into the 15 Computer Vision features (Laplacian variance, Tenengrad gradient, Immerkaer noise, Hasler-Süsstrunk colorfulness, Shannon entropy, Canny edge density, etc.), formulas, and code implementation.
- [**Patch-Based Quality Heatmap & Localization**](file:///d:/my%20computer/destop(backup)/IITH/docs/features/quality_heatmap.md): Spatial quality grid partitioning, continuous bicubic heatmap interpolation, JET colormap blending, and localized problem extraction.
- [**Explainable AI (XAI) Engine**](file:///d:/my%20computer/destop(backup)/IITH/docs/features/explainable_ai.md): Grounded decision explanations, technical feature domain translations, Random Forest importance weighting, and clear separation between confidence, metrics, and quality scores.
- [**Batch Image Analysis Engine**](file:///d:/my%20computer/destop(backup)/IITH/docs/features/batch_analysis.md): Fault-isolated batch processing, per-file error handling, and aggregated batch quality reporting.
- [**Model Training & Evaluation Results**](file:///d:/my%20computer/destop(backup)/IITH/docs/models/model_training_results.md): Complete machine learning benchmarks, classification metrics (accuracy, F1, confusion matrix), quality regressor performance, feature importance rankings, anti-leakage strategy, and artifact locations.
- [**System Architecture**](file:///d:/my%20computer/destop(backup)/IITH/docs/architecture/system_architecture.md): Full-stack architectural breakdown, multi-tier validation, local AI guarantee, and persistence model.
- [**REST API Reference**](file:///d:/my%20computer/destop(backup)/IITH/docs/api/api_reference.md): Endpoint specifications, request payloads, response schemas, and error definitions.

---

## 🛠️ Project Structure
```text
docs/
├── README.md                               # Documentation hub
├── testing/
│   └── testing_and_qa.md                   # QA, 51-test suite, edge cases & limitations
├── deployment/
│   └── docker_deployment.md                # Docker containerization & operations
├── features/
│   ├── feature_extraction.md               # CV feature extraction specifications
│   ├── quality_heatmap.md                  # Spatial heatmap and localization guide
│   ├── explainable_ai.md                   # Grounded decision explainability architecture
│   └── batch_analysis.md                   # Batch processing architecture
├── models/
│   └── model_training_results.md           # ML training results and benchmarks
├── architecture/
│   └── system_architecture.md              # Architecture and design principles
└── api/
    └── api_reference.md                    # REST API documentation
```
