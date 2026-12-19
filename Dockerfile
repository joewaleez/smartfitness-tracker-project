# Production image for the Smart Health & Fitness Tracker (Flask MVC app served by gunicorn)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/app/instance/health_tracker.db \
    FLASK_CONFIG=production

WORKDIR /app

# Install dependencies first so this layer is cached when only source code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Run as a non-root user
RUN useradd --create-home --uid 1000 appuser

COPY src/ ./src/
COPY run.py ./
COPY deployment/ ./deployment/

RUN mkdir -p /app/instance && chown -R appuser:appuser /app/instance
USER appuser

EXPOSE 8000
VOLUME ["/app/instance"]

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/login', timeout=4).status==200 else 1)"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "src:create_app()"]
