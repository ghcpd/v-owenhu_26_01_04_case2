# Start from a minimal, supported Python image
FROM python:3.11-slim

# Install runtime deps as non-root where possible
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_HOME=/opt/poetry

# Create a non-root user
RUN groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid appuser --shell /sbin/nologin --create-home appuser

WORKDIR /app

# Install OS-level dependencies required by some packages (kept minimal)
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Copy only what we need
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app
RUN chown -R appuser:appuser /app && find /app -type d -exec chmod 0755 {} + \
    && find /app -type f -exec chmod 0644 {} +

USER appuser

EXPOSE 8080

# Minimal healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import sys; from importlib import util; sys.exit(0 if util.find_spec('input') else 2)"

CMD ["python", "-u", "input.py"]
