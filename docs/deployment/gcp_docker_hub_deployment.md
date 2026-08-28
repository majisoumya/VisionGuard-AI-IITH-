# Google Cloud Platform (GCP) & Docker Hub Full Deployment Guide

This guide provides end-to-end instructions to:
1. Build both **Frontend** and **Backend** Docker images locally.
2. Verify them locally using Docker Compose.
3. Push both containers to **Docker Hub**.
4. Deploy both services to **Google Cloud Run (GCP)** with automatic **HTTPS**.

---

## 🏛️ GCP Microservice Architecture

```mermaid
flowchart TD
    User["🌐 User Browser\n(HTTPS: https://visionguard-frontend-*.a.run.app)"]
    
    subgraph GCPCloudRun ["Google Cloud Platform (GCP Cloud Run)"]
        FrontendService["Frontend Service (Nginx Container)\n• Image: docker.io/username/visionguard-frontend\n• Port: 80\n• Env: BACKEND_URL=https://visionguard-backend-*.a.run.app"]
        
        BackendService["Backend Service (FastAPI + OpenCV + ML)\n• Image: docker.io/username/visionguard-backend\n• Port: 8000\n• In-Memory ML Models v2.1.0\n• Ingests 15-D CV Vectors"]
    end
    
    User -->|HTTPS Request| FrontendService
    FrontendService -->|Static React Assets| User
    FrontendService -->|Proxy /api/ & /health| BackendService
```

---

## 📋 Prerequisites

1. **Docker Desktop** installed and running on your local machine.
2. A **Docker Hub Account** ([https://hub.docker.com](https://hub.docker.com)).
3. A **Google Cloud Platform (GCP)** Account ([https://cloud.google.com](https://cloud.google.com)).
4. *(Optional for CLI)* **Google Cloud SDK (`gcloud`)** installed.

---

## 🛠️ Phase 1: Build Docker Images Locally

Open your terminal in the root project directory (`visionguard-ai`):

### 1. Build Backend Image:
```bash
# Replace 'YOUR_DOCKERHUB_USERNAME' with your actual Docker Hub username
docker build -f docker/Dockerfile.backend -t YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest .
```

### 2. Build Frontend Image:
```bash
docker build -f docker/Dockerfile.frontend -t YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest .
```

---

## 🧪 Phase 2: Run & Verify Locally

Verify both containers work together locally using Docker Compose:

```bash
docker compose up --build -d
```

### Verification Checks:
* **Frontend Web App**: Open [http://localhost:3000](http://localhost:3000) or [http://localhost:5173](http://localhost:5173) in your browser.
* **Backend Health Check**: Open [http://localhost:8000/health](http://localhost:8000/health) (Should return `{"status":"ok", ...}`).
* **Swagger API Docs**: Open [http://localhost:8000/docs](http://localhost:8000/docs).
* **Test Image Analysis**: Upload a sample image on the dashboard and verify the quality score, defect diagnosis, and heatmap render.

Once verified, you can stop the local containers:
```bash
docker compose down
```

---

## 📤 Phase 3: Push Both Images to Docker Hub

### 1. Log in to Docker Hub:
```bash
docker login
```
*(Enter your Docker Hub username and password)*.

### 2. Push Backend Image:
```bash
docker push YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest
```

### 3. Push Frontend Image:
```bash
docker push YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest
```

*(Ensure the repositories on Docker Hub are set to **Public** so GCP can pull them without credentials, or configure GCP Artifact Registry credentials)*.

---

## ☁️ Phase 4: Deploy to Google Cloud Platform (GCP Cloud Run)

You can deploy using either the **GCP Web Console** (GUI) or the **gcloud CLI**.

---

### Method A: Deploy via GCP Web Console (Easiest — No CLI Required)

#### Step 4.1: Deploy Backend Service on Cloud Run
1. Go to **Google Cloud Console**: [https://console.cloud.google.com/run](https://console.cloud.google.com/run).
2. Click **Create Service**.
3. **Container image URL**: Enter `docker.io/YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest`.
4. **Service name**: `visionguard-backend`.
5. **Region**: Select a region close to your users (e.g., `us-central1`, `asia-south1`, `europe-west1`).
6. **Authentication**: Select **"Allow unauthenticated invocations"** (allows public API access).
7. Under **Container, Networking, Security**:
   * **Container port**: `8000`
   * **Memory**: `1 GiB`
   * **CPU**: `1`
8. Click **Create**.
9. 📋 **Copy your Backend URL** (e.g. `https://visionguard-backend-xxxx-uc.a.run.app`).

---

#### Step 4.2: Deploy Frontend Service on Cloud Run
1. Go back to Cloud Run and click **Create Service**.
2. **Container image URL**: Enter `docker.io/YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest`.
3. **Service name**: `visionguard-frontend`.
4. **Region**: Same region as the backend.
5. **Authentication**: Select **"Allow unauthenticated invocations"**.
6. Under **Container, Networking, Security**:
   * **Container port**: `80`
   * **Environment Variables**:
     * Add Name: `PORT`, Value: `80`
     * Add Name: `BACKEND_URL`, Value: `https://visionguard-backend-xxxx-uc.a.run.app` *(Paste your Step 4.1 Backend URL)*
7. Click **Create**.
8. 🌐 **Your Frontend is LIVE!** (e.g. `https://visionguard-frontend-xxxx-uc.a.run.app`).

---

### Method B: Deploy via `gcloud` CLI (1-Minute Command Line)

```bash
# 1. Login and set project
gcloud auth login
gcloud config set project YOUR_GCP_PROJECT_ID

# 2. Deploy Backend
gcloud run deploy visionguard-backend \
  --image=docker.io/YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest \
  --platform=managed \
  --region=us-central1 \
  --port=8000 \
  --memory=1Gi \
  --allow-unauthenticated

# Note down the returned backend URL: BACKEND_URL=https://visionguard-backend-xxxx.a.run.app

# 3. Deploy Frontend (pointing to backend URL)
gcloud run deploy visionguard-frontend \
  --image=docker.io/YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest \
  --platform=managed \
  --region=us-central1 \
  --port=80 \
  --set-env-vars=BACKEND_URL=https://visionguard-backend-xxxx.a.run.app,PORT=80 \
  --allow-unauthenticated
```

---

## 🔒 Custom Domain & HTTPS on GCP

GCP Cloud Run automatically provisions a **free Google-managed SSL Certificate (HTTPS)** for every service.

### Mapping a Custom Domain:
1. In the GCP Console, go to **Cloud Run** $\rightarrow$ Click **Manage Custom Domains**.
2. Click **Add Mapping** $\rightarrow$ Select `visionguard-frontend`.
3. Enter your domain (e.g. `quality.yourdomain.com`).
4. Add the provided DNS `CNAME` / `A` records to your DNS registrar (GoDaddy, Namecheap, Cloudflare, etc.).
5. Google will automatically issue and renew the SSL certificate for free.
