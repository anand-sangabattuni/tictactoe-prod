FROM python:3.12-slim

# Prevent Python from writing .pyc files and buffer logs for cloud monitoring
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Create a non-root user for security (required by most enterprise pipelines)
RUN adduser --disabled-password --gecos "" appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser app.py .

# Switch to non-root user
USER appuser

EXPOSE 8000

# Run with Gunicorn using 2 worker processes
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]
