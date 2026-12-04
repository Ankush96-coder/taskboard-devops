# Recipe for the TaskBoard Docker IMAGE. Every line is one "layer".
# Build:  docker build -t taskboard:local .
# Run:    docker run -p 8000:8000 taskboard:local      -> http://localhost:8000

# 1. Start from an official small Linux image that already has Python 3.12.
FROM python:3.12-slim

# 2. Python settings: no .pyc files, print logs immediately; the database lives in /data.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_DB=/data/tasks.db

# 3. All following commands run inside /app.
WORKDIR /app

# 4. Install libraries FIRST (only requirements.txt is copied), so Docker can reuse this layer
#    from cache when only your code changes - rebuilds become seconds instead of minutes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Now copy the code.
COPY app ./app

# 6. Security: run as a normal user, not root. /data is where the database is written.
RUN useradd --create-home appuser && mkdir -p /data && chown appuser /data
USER appuser

# 7. The pipeline passes the Git commit as APP_VERSION (shown at /api/health and on the page).
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

# 8. Documentation: the app listens on port 8000. Docker checks /api/health every 30 s.
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"

# 9. The command that starts the app when a container starts.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
