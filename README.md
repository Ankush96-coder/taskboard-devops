# TaskBoard – DevOps CI/CD Project

A FastAPI task board with a full DevOps pipeline: tested, containerised and deployed automatically on every push.

## Highlights
- FastAPI web app with a PostgreSQL (Neon) database
- pytest test suite
- Docker image and Docker Compose with persistent data
- **Jenkins** pipeline: test → build → deploy to **AWS EC2**
- The same pipeline as **GitLab CI/CD** (`.gitlab-ci.yml`)
- Rollback strategy using versioned images

## Tech stack
Python · FastAPI · PostgreSQL · pytest · Docker · Jenkins · GitLab CI/CD · AWS EC2 · Git

## Run locally
```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
pytest
# or with Docker:
docker compose up -d --build   # -> http://localhost:8080
```
