# Minimal, hardened container for the sample app
FROM python:3.11-slim

# Create a non-root user
RUN useradd --create-home appuser && mkdir /app && chown appuser:appuser /app
WORKDIR /app

# Install runtime dependencies as non-root
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . /app
RUN chown -R appuser:appuser /app
USER appuser

ENV PYTHONUNBUFFERED=1

# default command is to run the self-test
CMD ["python", "input.py", "--self-test"]