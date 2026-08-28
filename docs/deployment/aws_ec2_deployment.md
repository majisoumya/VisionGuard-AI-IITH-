# AWS EC2 Production Deployment Guide (Docker Compose & .env)

This guide provides end-to-end instructions for deploying **VisionGuard AI** to an **AWS EC2 instance** using **Docker Compose** and an environment configuration file (`.env`).

---

## 🏛️ Architecture Overview

```mermaid
flowchart TD
    User["🌐 Web Browser\n(http://YOUR_EC2_PUBLIC_IP)"] -->|Port 80| Frontend["Frontend Nginx Container\n• Serves React + Vite SPA\n• Reverse proxies /api/ & /health"]
    
    subgraph DockerComposeNetwork ["Docker Compose Bridge Network"]
        Frontend -->|Internal DNS: http://backend:8000| Backend["Backend Container\n• FastAPI + OpenCV + scikit-learn\n• Preloaded ML Models (v2.1.0)\n• Reads from .env"]
    end
    
    Backend --> VolUploads[("visionguard_uploads Volume\n(Uploads & Heatmaps)")]
    Backend --> VolData[("visionguard_data Volume\n(SQLite Database)")]
```

---

## 📋 Prerequisites

1. **Docker Desktop** installed locally.
2. A **Docker Hub Account** ([https://hub.docker.com](https://hub.docker.com)).
3. An active **AWS Free Tier Account** ([https://aws.amazon.com](https://aws.amazon.com)).

---

## 🛠️ Step 1: Build & Push Images to Docker Hub (Local Machine)

From your local machine terminal:

```bash
# 1. Log in to Docker Hub
docker login

# 2. Build Frontend & Backend images
docker build -f docker/Dockerfile.frontend -t YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest .
docker build -f docker/Dockerfile.backend -t YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest .

# 3. Push both images to Docker Hub
docker push YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest
docker push YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest
```

---

## ☁️ Step 2: Launch an AWS EC2 Instance

1. Open the [**AWS EC2 Console**](https://console.aws.amazon.com/ec2).
2. Click **"Launch instance"**:
   * **Name**: `visionguard-server`
   * **AMI**: `Ubuntu Server 24.04 LTS` (*Free tier eligible*)
   * **Instance type**: `t2.micro` *(or `t3.micro` — Free tier eligible)*
   * **Key pair**: Select *"Proceed without a key pair"* *(or use an existing key pair)*
3. **Network Settings** (Firewall / Security Group):
   * ✅ Check **"Allow HTTP traffic from the internet" (Port 80)**
   * ✅ Check **"Allow HTTPS traffic from the internet" (Port 443)**
   * ✅ Check **"Allow SSH traffic from anywhere" (Port 22)**
4. Click **"Launch instance"**.

---

## 🔓 Step 3: Configure Inbound Security Group Rules

1. In EC2 Console, go to **Instances** $\rightarrow$ Click your instance $\rightarrow$ Click the **"Security"** tab.
2. Click on the **Security Group link** $\rightarrow$ Click **"Edit inbound rules"**.
3. Ensure the following rules are present:

| Type | Port | Source | Description |
| :--- | :---: | :--- | :--- |
| **HTTP** | `80` | `0.0.0.0/0` (Anywhere-IPv4) | Web Dashboard |
| **Custom TCP** | `8000` | `0.0.0.0/0` (Anywhere-IPv4) | API & Swagger Docs |
| **SSH** | `22` | `0.0.0.0/0` (Anywhere-IPv4) | Remote Terminal Access |

4. Click **"Save rules"**.

---

## 💻 Step 4: Connect to Server & Install Docker

1. In EC2 Console, select your instance $\rightarrow$ Click **"Connect"** at top $\rightarrow$ Click **"Connect"** (EC2 Instance Connect).
2. Inside the browser terminal, install Docker and Docker Compose:

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-v2 && sudo systemctl enable --now docker
```

---

## 📝 Step 5: Create `.env` and `docker-compose.yml` on EC2

### 1. Create `.env` file:
```bash
nano .env
```
Paste this configuration:
```env
APP_NAME=VisionGuard AI
APP_ENV=production
DEBUG=False
PORT=8000

# Local SQLite Persistence
DATABASE_URL=sqlite:////app/backend/data/visionguard.db

# Optional Supabase Configuration (uncomment if using Supabase):
# DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@db.YOUR_REF.supabase.co:5432/postgres
# SUPABASE_URL=https://YOUR_REF.supabase.co
# SUPABASE_KEY=YOUR_SUPABASE_ANON_KEY

# Limits
MAX_UPLOAD_SIZE_MB=25
MAX_BATCH_SIZE=20
MAX_BATCH_TOTAL_SIZE_MB=100
```
*Save: `Ctrl + O` $\rightarrow$ `Enter`, Exit: `Ctrl + X`*.

---

### 2. Create `docker-compose.yml` file:
```bash
nano docker-compose.yml
```
Paste this configuration *(replace `YOUR_DOCKERHUB_USERNAME` on lines 5 and 23)*:
```yaml
version: "3.8"

services:
  backend:
    image: docker.io/YOUR_DOCKERHUB_USERNAME/visionguard-backend:latest
    container_name: visionguard-backend
    restart: always
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - visionguard_uploads:/app/backend/uploads
      - visionguard_data:/app/backend/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 15s
      timeout: 5s
      retries: 3
      start_period: 10s

  frontend:
    image: docker.io/YOUR_DOCKERHUB_USERNAME/visionguard-frontend:latest
    container_name: visionguard-frontend
    restart: always
    ports:
      - "80:80"
    environment:
      - PORT=80
      - BACKEND_URL=http://backend:8000
    depends_on:
      backend:
        condition: service_healthy

volumes:
  visionguard_uploads:
    driver: local
  visionguard_data:
    driver: local
```
*Save: `Ctrl + O` $\rightarrow$ `Enter`, Exit: `Ctrl + X`*.

---

## 🚀 Step 6: Pull Images & Start Services

```bash
# Pull the latest Docker images
sudo docker compose pull

# Launch containers in the background
sudo docker compose up -d
```

---

## 🌐 Step 7: Verify Live Deployment

Open your browser and navigate to your EC2 Public IP:

* 🎨 **Web Application**: `http://YOUR_EC2_PUBLIC_IP`
* 📖 **Interactive Swagger UI**: `http://YOUR_EC2_PUBLIC_IP:8000/docs`
* 🩺 **Backend Health Probe**: `http://YOUR_EC2_PUBLIC_IP:8000/health`

---

## 🛠️ Operational Maintenance Commands

| Task | Command |
| :--- | :--- |
| **Check container status** | `sudo docker compose ps` |
| **View live unified logs** | `sudo docker compose logs -f` |
| **Restart services** | `sudo docker compose restart` |
| **Update to latest Docker Hub build** | `sudo docker compose pull && sudo docker compose up -d --force-recreate` |
| **Stop application** | `sudo docker compose down` |
