# TaskFlow-App

![CI](https://github.com/nourmnada2001-afk/TaskFlow-App/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A clean, production-ready daily task management web application built with FastAPI and SQLite. Create tasks with priority levels and categories, toggle completion status, filter views (`All`, `Active`, `Completed`), and persist all data across container restarts via Docker volumes.

---

## Live Deployment (Render)

- **Platform:** Render (Free Instance — `$0 / month`, Docker runtime)
- **Repository:** `https://github.com/nourmnada2001-afk/TaskFlow-App`
- **Branch:** `feat/vps-deploy`
- **Web Dashboard:** `https://taskflow-app-xucd.onrender.com`
- **Swagger API Docs:** `https://taskflow-app-xucd.onrender.com/docs`
- **Health Endpoint:** `https://taskflow-app-xucd.onrender.com/health`

### Deployment & Verification Screenshots

- `docs/screenshots/06-render-docker-build-live.png` — Docker build completion and live server startup logs (`Deploy succeeded | Live`)
- `docs/screenshots/07-render-service-dashboard.png` — Render service overview showing `Live` status and `https://taskflow-app-xucd.onrender.com`
- `docs/screenshots/08-vps-live-app.png` — Live `TaskFlow-App` interface running in the browser with `API Healthy` status

---

## Tech Stack

- **Backend:** Python 3.11, FastAPI, Uvicorn, Pydantic v2
- **Database:** SQLite (WAL mode with Docker volume persistence)
- **Frontend:** Responsive HTML5, CSS3, Vanilla JavaScript (served via Jinja2)
- **Testing:** `pytest` + FastAPI `TestClient`
- **DevOps:** Multi-stage `Dockerfile` (non-root user + `HEALTHCHECK`), Docker Compose, `Makefile`, GitHub Actions CI

---

## Quick Start

### Option 1: Using `Makefile` (Recommended)

```bash
# Build the Docker image
make build

# Run container in detached mode with persistent SQLite volume
make run

# Stream live logs
make logs

# Run automated pytest suite inside Docker
make test

# Stop and remove running container
make stop

# Full cleanup (stop container and remove local image)
make clean

# Build and start using Docker Compose
make compose-up
```

### Option 2: Using Docker Compose

```bash
# Build and start in background
docker compose up -d --build

# Check container status and healthcheck
docker compose ps

# Stop and remove containers (preserves SQLite data volume)
docker compose down

# Stop and also wipe persisted SQLite volume
docker compose down -v
```

### Option 3: Using Raw Docker CLI

```bash
# Build
docker build -t taskflow-app:latest .

# Run
docker run -d \
  --name taskflow-app \
  --restart unless-stopped \
  -p 8000:8000 \
  -e PORT=8000 \
  -e DB_PATH=/app/data/taskflow.db \
  -v taskflow_data:/app/data \
  taskflow-app:latest

# Stop & remove
docker stop taskflow-app && docker rm taskflow-app

# Remove image
docker rmi taskflow-app:latest
```

---

## Configuration

| Variable  | Default                                                       | Description                         |
| :-------- | :------------------------------------------------------------ | :---------------------------------- |
| `PORT`    | `8000`                                                        | Port Uvicorn binds to on `0.0.0.0`. |
| `DB_PATH` | `/app/data/taskflow.db` (Docker) / `data/taskflow.db` (local) | SQLite database file location.      |

- **Port Mapping:** The container exposes port `8000` and maps `8000:8000` by default.
- **Volume Persistence:** Mounting `taskflow_data:/app/data` ensures tasks survive container restarts, stops, and image rebuilds.

---

## How to Test the Application

### 1. Health Endpoint (`curl`)

```bash
curl -i [https://taskflow-app-xucd.onrender.com/health](https://taskflow-app-xucd.onrender.com/health)
```

Expected response:

```json
{ "status": "ok" }
```

### 2. Interactive API Docs (Swagger UI)

Open `https://taskflow-app-xucd.onrender.com/docs` (or `http://localhost:8000/docs` locally) in your browser to test all endpoints:

- `GET /health`
- `GET /api/tasks` (supports `?status=all|active|completed`, `priority`, `category`)
- `POST /api/tasks`
- `GET /api/tasks/{task_id}`
- `PATCH /api/tasks/{task_id}`
- `PATCH /api/tasks/{task_id}/toggle`
- `DELETE /api/tasks/{task_id}`

### 3. Web UI Steps

1. Open `https://taskflow-app-xucd.onrender.com` (or `http://localhost:8000` locally).
2. Add a new task with a title, priority (`Low`, `Medium`, `High`), and optional category (e.g., `Study`, `DevOps`), then click **Add Task**.
3. Click the checkbox next to a task to mark it **Completed** or switch it back to **Active**.
4. Switch between **All**, **Active**, and **Completed** filter tabs and verify counters update automatically.
5. Click **Delete** to remove a task.
6. Run `docker compose restart` (or reload the page) and confirm persistence works.

### 4. Automated Test Suite (`pytest`)

```bash
docker run --rm -e DB_PATH=/tmp/test.db taskflow-app:latest pytest -v
```

---

## VPS / Container Deployment Guide

### 1. Connect to Your Server and Update Packages

```bash
ssh ubuntu@<VPS_IP>
sudo apt-get update && sudo apt-get upgrade -y
```

### 2. Install Git and Docker Engine + Compose Plugin

```bash
sudo apt-get install -y git ca-certificates curl

# Install Docker via official convenience script
curl -fsSL [https://get.docker.com](https://get.docker.com) | sudo sh

# Allow your user to run Docker without sudo
sudo usermod -aG docker $USER
newgrp docker

# Verify installations
git --version
docker --version
docker compose version
```

### 3. Open Firewall Port (UFW)

```bash
sudo ufw allow OpenSSH
sudo ufw allow 8000/tcp
sudo ufw enable
sudo ufw status
```

### 4. Clone, Build, and Run TaskFlow-App

```bash
git clone [https://github.com/nourmnada2001-afk/TaskFlow-App.git](https://github.com/nourmnada2001-afk/TaskFlow-App.git)
cd TaskFlow-App
git checkout feat/vps-deploy

# Build and launch in detached mode with restart policy and volume persistence
docker compose up -d --build

# Verify container health
docker compose ps
curl -fsS http://localhost:8000/health
```

---

## Production URLs

- **Live Web Dashboard:** `https://taskflow-app-xucd.onrender.com`
- **Live Swagger API Docs:** `https://taskflow-app-xucd.onrender.com/docs`
- **Live Health Endpoint:** `https://taskflow-app-xucd.onrender.com/health`
