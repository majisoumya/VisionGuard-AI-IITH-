# Docker Containerization & Production Deployment

This document provides instructions for building, deploying, and operating **VisionGuard AI** in isolated Docker containers with automated data persistence.

---

## 🏛️ Container Architecture

```mermaid
flowchart LR
    subgraph HostBrowser [Client Browser]
        User[Web User]
    end

    subgraph DockerCompose [Docker Compose Network]
        Nginx[Frontend: Nginx Reverse Proxy\nPort 3000 / 5173]
        FastAPI[Backend: FastAPI + OpenCV + scikit-learn\nPort 8000]
    end

    subgraph Volumes [Persistent Docker Volumes]
        VolUploads[(visionguard_uploads\nImages & Heatmaps)]
        VolData[(visionguard_data\nSQLite DB Fallback)]
    end

    User -->|HTTP Requests| Nginx
    Nginx -->|/ Static Assets| Nginx
    Nginx -->|/api and /health Proxy| FastAPI
    FastAPI -->|Store Images & Heatmaps| VolUploads
    FastAPI -->|Persist Metadata| VolData
    FastAPI -.->|Optional Cloud Sync| Supabase[(Supabase PostgreSQL)]
```

---

## 🚀 Quickstart: Single-Command Launch

To build and run the entire full-stack system with a single command:

```powershell
docker compose up --build -d
```

### Access URLs:
* **Frontend Web Dashboard**: [http://localhost:3000](http://localhost:3000) or [http://localhost:5173](http://localhost:5173)
* **Backend API Docs (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **Application Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## ⚙️ Environment Variables Reference

Configure these in `docker-compose.yml` or a `.env` file in the root directory:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `DATABASE_URL` | `sqlite:////app/backend/data/visionguard.db` | SQLAlchemy connection URI. Replace with your Supabase PostgreSQL pooled string for cloud persistence. |
| `MAX_UPLOAD_SIZE_MB` | `25` | Maximum allowed individual file size in megabytes. |
| `MAX_BATCH_SIZE` | `20` | Maximum number of images allowed per batch upload. |
| `MAX_BATCH_TOTAL_SIZE_MB` | `100` | Maximum combined file payload size for batch requests. |
| `CORS_ORIGINS` | `["http://localhost:3000","http://localhost:5173"]` | Authorized CORS origins for frontend-to-backend communication. |
| `APP_ENV` | `production` | Environment runtime profile (`production` or `development`). |
| `PORT` | `8000` | Port for the Uvicorn ASGI server. |

---

## 🧠 Machine Learning Model Bundling & Inference

* **Model Artifact Location**: Stored at `/app/ml/models/` inside the container:
  * `quality_classifier.joblib`
  * `quality_regressor.joblib`
  * `feature_names.json`
  * `model_metadata.json`
* **In-Memory Preloading**: The models are automatically deserialized into RAM during container startup (`lifespan` in `app.main:app`), ensuring immediate $< 50\text{ms}$ inference latency on the first user request.
* **100% Local Inference**: No external cloud AI vision APIs are accessed. All spatial filtering, feature extraction, and ML predictions run entirely within the container CPU environment.

---

## 💾 Data & Volume Persistence

Two named Docker volumes ensure no data is lost when containers restart or rebuild:

1. **`visionguard_uploads`**:
   * Container path: `/app/backend/uploads`
   * Stores original uploaded images and generated spatial quality heatmap overlays.
2. **`visionguard_data`**:
   * Container path: `/app/backend/data`
   * Stores the persistent SQLite database file `visionguard.db` (when not using Supabase cloud PostgreSQL).

---

## 🛠️ Operational Commands & Troubleshooting

### 1. View Live Logs:
```powershell
# View logs from all services
docker compose logs -f

# View backend logs only
docker compose logs -f backend
```

### 2. Stop Containers:
```powershell
docker compose down
```

### 3. Common Troubleshooting Issues:

#### Issue 1: Port Conflict (`port is already allocated`)
* **Cause**: Another service or dev server is using port `8000`, `3000`, or `5173`.
* **Fix**: Stop existing local dev processes, or modify the host port in `docker-compose.yml` (e.g. `"8080:8000"`).

#### Issue 2: Backend Healthcheck Failing
* **Cause**: Container took longer than 10 seconds to load Python libraries or database tables.
* **Fix**: Check container logs with `docker compose logs backend`. The healthcheck automatically retries 3 times with a 15-second interval.

#### Issue 3: Uploads Failing with 413 Payload Too Large
* **Cause**: Upload exceeds `client_max_body_size` or `MAX_UPLOAD_SIZE_MB`.
* **Fix**: Nginx is pre-configured with `client_max_body_size 100M;`. Ensure batch payloads stay under 100MB.
