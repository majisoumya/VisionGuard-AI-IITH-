# VisionGuard AI — System Architecture

VisionGuard AI is designed with a strict clean architecture separating API transport, database persistence, image validation, and local machine learning inference.

---

## 🏛️ High-Level System Architecture

```text
[ React 18 + TypeScript + Vite UI ]
                │
                │  HTTP / JSON & Multipart
                ▼
[ FastAPI Backend (Python 3.11) ]
  ├── core/            --> Settings (Pydantic), Database Session Providers
  ├── schemas/         --> Pydantic Data Contracts & API DTOs
  ├── api/v1/          --> Route Handlers (Health, Upload, Analyses)
  ├── services/        --> Validation Service, Storage Service, Analysis Persistence
  └── ml/              --> Local OpenCV Feature Extraction & ML Classifiers
                │
                │  SQLAlchemy 2.0 ORM
                ▼
[ Database Layer: PostgreSQL (Supabase) / Local SQLite ]
```

---

## 🔒 Strict Local AI Guarantee

* **Zero External AI Services**: No OpenAI Vision, Google Cloud Vision, AWS Rekognition, or Azure Computer Vision.
* **No Cloud API Keys Required**: All calculations occur on the host CPU/GPU using OpenCV, NumPy, and scikit-learn.
* **Privacy by Design**: Images are processed directly within the application boundary.

---

## 🧩 Layer Responsibilities

### 1. Presentation Layer (`frontend/`)
* Built with React 18, TypeScript, and Vite.
* Provides real-time health monitoring, image drag-and-drop ingestion, defect breakdown, and explainability visualizations.

### 2. Transport Layer (`backend/app/api/`)
* FastAPI controllers handling HTTP requests, headers, query parameters, multipart form parsing, and status code serialization.
* All routes utilize Pydantic models for strict input validation and response shaping.

### 3. Service & Validation Layer (`backend/app/services/`)
* **`ImageValidatorService`**: 5-stage validation pipeline protecting against corrupted files, mime mismatches, oversized payloads, and malicious byte sequences.
* **`AnalysisService`**: Business logic for database transactions, pagination, filtering, and cascading deletions.

### 4. Computer Vision & ML Layer (`backend/app/ml/` and `ml/`)
* **`ImageFeatureExtractor`**: Extracts 15 continuous quality metrics from image tensors.
* Shared between production runtime backend and offline training workflows.

### 5. Persistence Layer (`backend/app/models/` and `backend/app/core/database.py`)
* SQLAlchemy 2.0 ORM managing `analyses` and `detected_issues` tables.
* Dynamic multi-engine support: Supabase PostgreSQL in staging/production, local SQLite in offline development.
