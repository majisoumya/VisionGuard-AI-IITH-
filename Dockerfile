# ==========================================
# Stage 1: Build React + TypeScript Frontend
# ==========================================
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm install

COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Production Python Backend + ML
# ==========================================
FROM python:3.11-slim

WORKDIR /app

# Install system runtime dependencies for OpenCV & healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv for ultra-fast dependency installation
RUN pip install --no-cache-dir uv

# Copy and install backend dependencies
COPY backend/requirements.txt /app/backend/requirements.txt
RUN uv pip install --system --no-cache-dir -r /app/backend/requirements.txt

# Copy ML models and backend application code
COPY ml /app/ml
COPY backend /app/backend

# Copy compiled frontend assets from Stage 1 into frontend/dist
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

# Create storage directories for media and database persistence
RUN mkdir -p /app/backend/uploads /app/backend/data

# Environment configuration
ENV PYTHONPATH=/app/backend:/app
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV HOST=0.0.0.0

EXPOSE 8000

# Health check probe
HEALTHCHECK --interval=20s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

WORKDIR /app/backend
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
