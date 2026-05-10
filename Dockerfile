# Multi-stage Dockerfile for Deepfake Detection System

# Stage 1: Builder
FROM python:3.10-slim as builder

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    git \
    wget \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip setuptools wheel && \
    pip install -r requirements.txt

# Stage 2: Runtime
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TORCH_HOME=/app/models \
    CUDA_VISIBLE_DEVICES=0

# Copy application code
COPY src/ ./src/
COPY app/ ./app/
COPY configs/ ./configs/
COPY checkpoints/ ./checkpoints/

# Create necessary directories
RUN mkdir -p /app/data /app/results /app/logs

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import streamlit; print('healthy')" || exit 1

# Expose ports
EXPOSE 8501 8000 8888

# Default command: Run Streamlit app
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]

# Alternative: Run FastAPI
# CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]

# Labels for metadata
LABEL maintainer="Aasiya <aasiya@example.com>"
LABEL description="Deepfake Detection System using CNN+LSTM"
LABEL version="1.0.0"
