"""The web app (FastAPI). It serves:
  GET    /                     the web page (app/static/index.html)
  GET    /api/health           "is the app alive?" + version  (used by Docker, Jenkins and GitLab)
  GET    /api/tasks            list tasks
  POST   /api/tasks            add a task           {"title": "Learn Docker"}
  PATCH  /api/tasks/{id}       change a task        {"done": true}
  DELETE /api/tasks/{id}       delete a task
Interactive API docs: /docs

Run on your PC:   uvicorn app.main:app --reload
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import db

# The CI/CD pipeline sets APP_VERSION to the Git commit it built, so you can SEE which code is live.
APP_VERSION = os.environ.get("APP_VERSION", "dev")
STATIC = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()          # runs once when the server starts: create the table if missing
    yield


app = FastAPI(title="TaskBoard", version=APP_VERSION, lifespan=lifespan)


# ---- Input models (Pydantic checks the JSON for us; bad input -> automatic 422 error) ----
class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class TaskPatch(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    done: bool | None = None


# ---- Routes ----
@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "version": APP_VERSION}


@app.get("/api/tasks")
def get_tasks() -> list[dict]:
    return db.list_tasks()


@app.post("/api/tasks", status_code=status.HTTP_201_CREATED)
def create_task(body: TaskIn) -> dict:
    return db.add_task(body.title.strip())


@app.patch("/api/tasks/{task_id}")
def change_task(task_id: int, body: TaskPatch) -> dict:
    task = db.update_task(task_id, title=body.title, done=body.done)
    if task is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
    return task


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_task(task_id: int) -> None:
    if not db.delete_task(task_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
