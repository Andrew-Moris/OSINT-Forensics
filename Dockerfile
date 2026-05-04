FROM python:3.11-slim

# Install chromium and chromium-driver
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Configure evidence directory for output
RUN mkdir -p /app/evidence
ENV EVIDENCE_DIR=/app/evidence

# Set unbuffered output for python
ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "main.py"]
