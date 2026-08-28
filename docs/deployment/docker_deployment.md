# Docker Containerization & Free Cloud Deployment Guide

This document provides complete instructions for running **VisionGuard AI** locally via Docker, and deploying it to **100% free cloud hosting platforms** (Render, Hugging Face Spaces, Koyeb, and Vercel/Netlify).

---

## 🌐 Free Cloud Deployment Options Comparison

| Platform | Best Used For | Free Tier Specs | Supported Setup | Custom Domain & SSL |
| :--- | :--- | :--- | :--- | :---: |
| **[AWS EC2](file:///d:/my%20computer/destop(backup)/IITH/docs/deployment/aws_ec2_deployment.md)** *(Production Choice)* | Full Production Cloud | 750 hrs/month Free | `docker-compose.yml` + `.env` | ✅ Full Control |
| **[Render.com](https://render.com)** | Full-Stack Web App | 512 MB RAM, 0.1 CPU | Root `Dockerfile` | ✅ Free HTTPS |
| **[Hugging Face Spaces](https://huggingface.co/spaces)** | AI / ML Demopage | **16 GB RAM**, 2 vCPUs | Docker SDK Space | ✅ Free HTTPS |
| **[Koyeb](https://koyeb.com)** | Micro Container | 512 MB RAM, 0.1 CPU | Custom Dockerfile | ✅ Free HTTPS |

---

## 🚀 Method 1: Deploy on Render.com (100% Free Docker Web Service)

Render allows you to deploy the full-stack container (React Frontend + FastAPI Backend + OpenCV + ML Models) directly from your GitHub repository for free.

### Step-by-Step Instructions:

1. **Push your code to GitHub**:
   Ensure your repository contains the root [`Dockerfile`](file:///d:/my%20computer/destop(backup)/IITH/Dockerfile) and the trained models in `ml/models/`.

2. **Create a Free Account on Render**:
   Go to [https://render.com](https://render.com) and sign up with your GitHub account.

3. **Create a New Web Service**:
   * Click **New +** $\rightarrow$ **Web Service**.
   * Choose **"Build and deploy from a Git repository"** and select your VisionGuard repository.

4. **Configure Service Settings**:
   * **Name**: `visionguard-ai`
   * **Region**: Choose closest to you (e.g. *Singapore*, *Frankfurt*, *Oregon*).
   * **Branch**: `main` (or your default branch).
   * **Runtime**: **Docker**.
   * **Dockerfile Path**: `Dockerfile` (root).
   * **Instance Type**: **Free** (512 MB RAM, 0.1 CPU).

5. **Set Environment Variables**:
   Under the **Environment Variables** tab, add:
   * `APP_NAME` = `VisionGuard AI`
   * `APP_ENV` = `production`
   * `DEBUG` = `False`
   * `PORT` = `8000`
   * `DATABASE_URL` = `sqlite:////app/backend/data/visionguard.db` *(or your Supabase PostgreSQL URI)*

6. **Click "Deploy Web Service"**:
   Render will build the Docker container (compiling the React frontend in Stage 1 and bundling Python + OpenCV + ML models in Stage 2).
   Once deployed, Render gives you a public URL (e.g. `https://visionguard-ai.onrender.com`).

---

## 🤗 Method 2: Deploy on Hugging Face Spaces (Free 16GB RAM for AI/ML)

Hugging Face Spaces provides **2 vCPUs and 16 GB of RAM for free**, making it the best option for Computer Vision and AI workloads.

### Step-by-Step Instructions:

1. **Create a Space on Hugging Face**:
   * Sign in to [https://huggingface.co](https://huggingface.co).
   * Click **Spaces** $\rightarrow$ **Create new Space**.
   * **Space Name**: `visionguard-ai`
   * **Space SDK**: Choose **Docker** $\rightarrow$ **Blank**.
   * **Space Hardware**: **Free (CPU Basic • 2 vCPU • 16 GB RAM)**.
   * **Visibility**: Public.

2. **Clone & Push Repository to Space**:
   ```bash
   # Add Hugging Face Space remote
   git remote add space https://huggingface.co/spaces/YOUR-USERNAME/visionguard-ai
   
   # Push code to Hugging Face
   git push space main
   ```

3. **Configure README Frontmatter for Hugging Face**:
   Create a `README.md` file in the root containing this frontmatter header:
   ```yaml
   ---
   title: VisionGuard AI
   emoji: 🛡️
   colorFrom: blue
   colorTo: indigo
   sdk: docker
   app_port: 8000
   pinned: false
   ---
   ```

4. **Live Deployment**:
   Hugging Face builds your `Dockerfile` automatically and serves the application live with a permanent public link.

---

## ⚡ Method 3: Deploy on Koyeb (Free Cloud Container)

1. Sign in to [https://app.koyeb.com](https://app.koyeb.com).
2. Click **Create Service** $\rightarrow$ **GitHub**.
3. Select your repository.
4. **Builder**: Choose **Dockerfile**.
5. **Port**: Set exposed port to `8000`.
6. **Plan**: Select **Free (Nano)**.
7. Click **Deploy**. Koyeb will generate an active HTTPS URL (`https://your-app.koyeb.app`).

---

## 🖥️ Local Docker Run (Quickstart)

To run locally with Docker Compose:

```powershell
docker compose up --build -d
```

### Access URLs:
* **Frontend Web Dashboard**: [http://localhost:3000](http://localhost:3000) or [http://localhost:5173](http://localhost:5173)
* **Backend API Docs (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **Application Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 💾 Data & Volume Persistence

Two Docker volumes ensure no data loss on container restart:
1. **`visionguard_uploads`** (`/app/backend/uploads`): Persists uploaded images and generated spatial heatmaps.
2. **`visionguard_data`** (`/app/backend/data`): Persists the local SQLite database.
