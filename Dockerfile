FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system security updates
RUN apt-get update && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Create non-root user for application
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy application files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY input.py .

# Set secure permissions on files
RUN chmod 644 input.py requirements.txt && \
    chmod 755 /app

# Switch to non-root user
USER appuser

# Set environment variables for hardened execution
ENV API_KEY=""
ENV DB_PATH="./app.db"
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sqlite3; sqlite3.connect(os.getenv('DB_PATH', './app.db'))" || exit 1

# Run application
ENTRYPOINT ["python"]
CMD ["input.py"]
