FROM python:3.11-slim

# Create a non-root user for running the app
RUN useradd --create-home --shell /bin/bash appuser && \
    apt-get update && apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . /app
RUN chown -R appuser:appuser /app && chmod -R 700 /app

USER appuser
ENV PYTHONUNBUFFERED=1

# Minimal startup (non-root) and explicit entrypoint
ENTRYPOINT ["python", "input.py"]
