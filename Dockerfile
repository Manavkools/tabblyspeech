FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    wget \
    curl \
    build-essential \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Clone and install CSM model from GitHub repository
RUN git clone https://github.com/SesameAILabs/csm.git /app/csm

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install CSM model dependencies
RUN cd /app/csm && pip install -e .

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/models /app/audio

# Set environment variables for model caching and disable lazy compilation
ENV HF_HOME=/app/models
ENV TRANSFORMERS_CACHE=/app/models
ENV NO_TORCH_COMPILE=1

# Expose port
EXPOSE 8000

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run the application
CMD ["python", "app.py"]
