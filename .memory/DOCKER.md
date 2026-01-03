# EZ-VPN Docker Setup & Operations Guide

This document provides complete Docker configuration and commands for local development of EZ-VPN.

---

## Docker Usage in EZ-VPN

Docker is used in two contexts:

1. **Local Development**: Optional docker-compose for running backend + frontend + Firestore emulator
2. **Production Deployment**: Docker images deployed to Cloud Run (frontend and backend)

---

## Local Development (docker-compose)

### docker-compose.yml

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.dev
    ports:
      - "8080:8080"
    volumes:
      - ./backend:/app
      - /app/venv  # Prevent overwriting venv
    environment:
      - GCP_PROJECT_ID=${GCP_PROJECT_ID}
      - FIRESTORE_EMULATOR_HOST=firestore:8080
      - LOG_LEVEL=DEBUG
    env_file:
      - ./backend/.env
    depends_on:
      - firestore
    command: uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    ports:
      - "5173:5173"  # Vite default port
    volumes:
      - ./frontend:/app
      - /app/node_modules  # Prevent overwriting node_modules
    environment:
      - VITE_API_BASE_URL=http://localhost:8080/api/v1
    command: npm run dev -- --host 0.0.0.0

  firestore:
    image: gcr.io/google.com/cloudsdktool/google-cloud-cli:latest
    ports:
      - "8081:8080"  # Firestore emulator UI
    command: >
      gcloud emulators firestore start
      --host-port=0.0.0.0:8080

networks:
  default:
    name: ez-vpn-network
```

---

## Docker Commands

### Start All Services

```bash
# Start all containers (backend, frontend, Firestore emulator)
docker-compose up

# Start in detached mode (background)
docker-compose up -d

# Rebuild and start (after changing Dockerfile)
docker-compose up --build

# Start specific service only
docker-compose up backend
```

### Stop Services

```bash
# Stop all containers
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v

# Stop specific service
docker-compose stop backend
```

### View Logs

```bash
# View logs from all containers
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View logs from specific service
docker-compose logs backend
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Execute Commands in Running Containers

```bash
# Open bash shell in backend container
docker-compose exec backend bash

# Run backend tests
docker-compose exec backend pytest

# Install new backend dependency
docker-compose exec backend pip install new-package

# Open shell in frontend container
docker-compose exec frontend sh

# Install new frontend dependency
docker-compose exec frontend npm install new-package
```

### Restart Services

```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### View Running Containers

```bash
# List running containers
docker-compose ps

# View resource usage
docker-compose top
```

---

## Development Dockerfiles

### backend/Dockerfile.dev

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8080

# Command (overridden in docker-compose)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--reload"]
```

### frontend/Dockerfile.dev

```dockerfile
FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package.json package-lock.json ./

# Install dependencies
RUN npm ci

# Copy application code
COPY . .

# Expose Vite dev server port
EXPOSE 5173

# Command (overridden in docker-compose)
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

---

## Production Dockerfiles

### backend/Dockerfile (Production)

```dockerfile
# Multi-stage build for smaller image
FROM python:3.11-slim as builder

WORKDIR /app

# Install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir --user -r requirements.txt

# Final stage
FROM python:3.11-slim

WORKDIR /app

# Copy dependencies from builder
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY . .

# Set Python path
ENV PATH=/root/.local/bin:$PATH

# Non-root user for security
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8080/health || exit 1

# Command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "2"]
```

### frontend/Dockerfile (Production)

```dockerfile
# Build stage
FROM node:20-alpine as builder

WORKDIR /app

# Copy package files
COPY package.json package-lock.json ./

# Install dependencies
RUN npm ci --only=production

# Copy application code
COPY . .

# Build for production
RUN npm run build

# Production stage - serve with nginx
FROM nginx:alpine

# Copy built files from builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
  CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# Command
CMD ["nginx", "-g", "daemon off;"]
```

### frontend/nginx.conf

```nginx
server {
    listen 80;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    # Cache static assets
    location /assets/ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # SPA fallback
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Security headers
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}
```

---

## Building Production Images

### Backend

```bash
# Build backend image
cd backend
docker build -t ez-vpn-backend:latest -f Dockerfile .

# Build with specific tag
docker build -t ez-vpn-backend:v1.0.0 -f Dockerfile .

# Build and push to GCP Artifact Registry
docker build -t gcr.io/your-project-id/ez-vpn-backend:latest .
docker push gcr.io/your-project-id/ez-vpn-backend:latest
```

### Frontend

```bash
# Build frontend image
cd frontend
docker build -t ez-vpn-frontend:latest -f Dockerfile .

# Build with specific tag
docker build -t ez-vpn-frontend:v1.0.0 -f Dockerfile .

# Build and push to GCP Artifact Registry
docker build -t gcr.io/your-project-id/ez-vpn-frontend:latest .
docker push gcr.io/your-project-id/ez-vpn-frontend:latest
```

---

## Testing Images Locally

### Run Backend Locally

```bash
# Run backend container
docker run -p 8080:8080 \
  -e GCP_PROJECT_ID=your-project-id \
  -e FIRESTORE_EMULATOR_HOST=host.docker.internal:8081 \
  ez-vpn-backend:latest

# Run with environment file
docker run -p 8080:8080 \
  --env-file backend/.env \
  ez-vpn-backend:latest

# Test health endpoint
curl http://localhost:8080/health
```

### Run Frontend Locally

```bash
# Run frontend container
docker run -p 8080:80 ez-vpn-frontend:latest

# Test in browser
open http://localhost:8080
```

---

## GCP Cloud Build

### Backend Cloud Build Configuration

**backend/cloudbuild.yaml**:
```yaml
steps:
  # Build the container image
  - name: 'gcr.io/cloud-builders/docker'
    args:
      - 'build'
      - '-t'
      - 'gcr.io/$PROJECT_ID/ez-vpn-backend:$COMMIT_SHA'
      - '-t'
      - 'gcr.io/$PROJECT_ID/ez-vpn-backend:latest'
      - '.'
    dir: 'backend'

  # Push the container image to Artifact Registry
  - name: 'gcr.io/cloud-builders/docker'
    args:
      - 'push'
      - 'gcr.io/$PROJECT_ID/ez-vpn-backend:$COMMIT_SHA'

  - name: 'gcr.io/cloud-builders/docker'
    args:
      - 'push'
      - 'gcr.io/$PROJECT_ID/ez-vpn-backend:latest'

  # Deploy container image to Cloud Run
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: gcloud
    args:
      - 'run'
      - 'deploy'
      - 'ez-vpn-backend'
      - '--image'
      - 'gcr.io/$PROJECT_ID/ez-vpn-backend:$COMMIT_SHA'
      - '--region'
      - 'us-central1'
      - '--platform'
      - 'managed'
      - '--allow-unauthenticated'

images:
  - 'gcr.io/$PROJECT_ID/ez-vpn-backend:$COMMIT_SHA'
  - 'gcr.io/$PROJECT_ID/ez-vpn-backend:latest'
```

### Frontend Cloud Build Configuration

**frontend/cloudbuild.yaml**:
```yaml
steps:
  # Build the container image
  - name: 'gcr.io/cloud-builders/docker'
    args:
      - 'build'
      - '-t'
      - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:$COMMIT_SHA'
      - '-t'
      - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:latest'
      - '--build-arg'
      - 'VITE_API_BASE_URL=https://api.your-domain.com/api/v1'
      - '.'
    dir: 'frontend'

  # Push the container image to Artifact Registry
  - name: 'gcr.io/cloud-builders/docker'
    args:
      - 'push'
      - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:$COMMIT_SHA'

  - name: 'gcr.io/cloud-builders/docker'
    args:
      - 'push'
      - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:latest'

  # Deploy container image to Cloud Run
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: gcloud
    args:
      - 'run'
      - 'deploy'
      - 'ez-vpn-frontend'
      - '--image'
      - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:$COMMIT_SHA'
      - '--region'
      - 'us-central1'
      - '--platform'
      - 'managed'
      - '--allow-unauthenticated'

images:
  - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:$COMMIT_SHA'
  - 'gcr.io/$PROJECT_ID/ez-vpn-frontend:latest'
```

---

## Troubleshooting

### Common Issues

**Issue**: `ERROR: failed to solve: frontend: failed to compute cache key`
- **Solution**: Run `docker-compose build --no-cache frontend`

**Issue**: Backend container exits immediately
- **Solution**: Check logs with `docker-compose logs backend`. Likely missing environment variables.

**Issue**: Cannot connect to Firestore emulator
- **Solution**: Ensure `FIRESTORE_EMULATOR_HOST` environment variable is set correctly

**Issue**: `ModuleNotFoundError` in backend
- **Solution**: Rebuild container with `docker-compose up --build backend`

**Issue**: Frontend shows "Cannot connect to API"
- **Solution**: Check `VITE_API_BASE_URL` points to correct backend URL

**Issue**: Port already in use
- **Solution**:
  ```bash
  # Find process using port 8080
  lsof -i :8080
  # Kill process
  kill -9 <PID>
  # Or change port in docker-compose.yml
  ```

**Issue**: Firestore emulator data persists between restarts
- **Solution**: `docker-compose down -v` to remove volumes

---

## Development Workflow

### Initial Setup

```bash
# 1. Clone repository
git clone https://github.com/your-org/ez-vpn.git
cd ez-vpn

# 2. Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# 3. Start all services
docker-compose up

# 4. In separate terminal, run backend tests
docker-compose exec backend pytest

# 5. In separate terminal, run frontend tests
docker-compose exec frontend npm test
```

### Daily Development

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Make code changes (hot reload enabled)
# Changes to backend/frontend code will auto-reload

# Run tests after changes
docker-compose exec backend pytest
docker-compose exec frontend npm test

# Stop services at end of day
docker-compose down
```

### Adding New Dependencies

**Backend**:
```bash
# Add to requirements.txt
echo "new-package==1.0.0" >> backend/requirements.txt

# Rebuild container
docker-compose up --build backend

# Or install in running container
docker-compose exec backend pip install new-package==1.0.0
```

**Frontend**:
```bash
# Install in running container
docker-compose exec frontend npm install new-package

# Or rebuild
docker-compose up --build frontend
```

---

## Image Size Optimization

### Tips for Smaller Images

1. **Use slim/alpine base images**: `python:3.11-slim`, `node:20-alpine`
2. **Multi-stage builds**: Separate build and runtime stages
3. **Remove build dependencies**: Only install runtime deps in final stage
4. **Use .dockerignore**: Exclude unnecessary files

### .dockerignore (Backend)

```
# backend/.dockerignore
__pycache__
*.pyc
*.pyo
*.pyd
.pytest_cache
.coverage
htmlcov
.env
.venv
venv
*.log
.git
.gitignore
README.md
tests
docs
```

### .dockerignore (Frontend)

```
# frontend/.dockerignore
node_modules
.git
.gitignore
README.md
*.log
dist
.env.local
.env.development
tests
docs
```

---

## Security Best Practices

1. **Non-root user**: Run containers as non-root user (appuser)
2. **No secrets in images**: Use environment variables or Secret Manager
3. **Minimal base images**: Use slim/alpine variants
4. **Health checks**: Add HEALTHCHECK to Dockerfiles
5. **Security scanning**: Use `docker scan` or Trivy
6. **Keep updated**: Regularly update base images

```bash
# Scan image for vulnerabilities
docker scan ez-vpn-backend:latest

# Or use Trivy
trivy image ez-vpn-backend:latest
```

---

## Quick Reference

### Most Common Commands

```bash
# Start everything
docker-compose up -d

# View logs
docker-compose logs -f backend

# Run backend tests
docker-compose exec backend pytest

# Run frontend tests
docker-compose exec frontend npm test

# Rebuild after code changes
docker-compose up --build

# Stop everything
docker-compose down

# Clean slate (remove volumes)
docker-compose down -v

# Shell into backend
docker-compose exec backend bash

# Shell into frontend
docker-compose exec frontend sh
```

---

**Last Updated**: 2024-12-28
**Review**: After Docker configuration changes
