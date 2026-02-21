# OGC API - Processes backend
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application
COPY app/ ./app/
COPY scripts/ ./scripts/
COPY config_template.json .

# Default: use config.json if mounted; else copy template as config
RUN cp config_template.json config.json

EXPOSE 8000

# Run with uvicorn; bind and port can be overridden via env
CMD ["uvicorn", "app.server:app", "--host", "0.0.0.0", "--port", "8000"]
