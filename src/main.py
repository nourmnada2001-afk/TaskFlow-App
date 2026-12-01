import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src import database
from src.models import HealthResponse, Priority, TaskCreate, TaskResponse, TaskUpdate

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    database.init_db()
    yield


app = FastAPI(
    title="TaskFlow-App",
    description="Production-ready daily task management API and web dashboard with SQLite persistence.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def dashboard(request: Request) -> HTMLResponse:
    """Serve the responsive TaskFlow-App web interface."""
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """Liveness endpoint used by Docker HEALTHCHECK and VPS monitoring."""
    return HealthResponse(status="ok")


@app.get("/api/tasks", response_model=list[TaskResponse], tags=["Tasks"])
async def list_tasks(
    status_filter: Literal["all", "active", "completed"] = Query(
        default="all", alias="status", description="Filter tasks by status."
    ),
    priority: Optional[Priority] = Query(default=None, description="Filter by priority."),
    category: Optional[str] = Query(default=None, description="Filter by category."),
) -> list[dict]:
    """List tasks with optional filtering by status, priority, and category."""
    return database.list_tasks(
        status_filter=status_filter,
        priority=priority.value if priority else None,
        category=category,
    )


@app.post(
    "/api/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
)
async def create_task(payload: TaskCreate) -> dict:
    """Create a new task and persist it to SQLite."""
    return database.create_task(
        title=payload.title,
        priority=payload.priority.value,
        category=payload.category or "General",
    )


@app.get("/api/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def get_task(task_id: int) -> dict:
    """Retrieve a single task by ID."""
    task = database.get_task(task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    return task


@app.patch("/api/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def update_task(task_id: int, payload: TaskUpdate) -> dict:
    """Partially update a task's title, priority, category, or completion state."""
    updated = database.update_task(
        task_id,
        title=payload.title,
        priority=payload.priority.value if payload.priority else None,
        category=payload.category,
        completed=payload.completed,
    )
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    return updated


@app.patch("/api/tasks/{task_id}/toggle", response_model=TaskResponse, tags=["Tasks"])
async def toggle_task(task_id: int) -> dict:
    """Toggle a task between active and completed."""
    updated = database.toggle_task(task_id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    return updated


@app.delete("/api/tasks/{task_id}", tags=["Tasks"])
async def delete_task(task_id: int) -> dict[str, object]:
    """Delete a task permanently."""
    deleted = database.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    return {"deleted": True, "id": task_id}


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("src.main:app", host="0.0.0.0", port=port)
