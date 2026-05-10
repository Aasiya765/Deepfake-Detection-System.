# 🚀 Installation & Setup Guide

Complete guide to get the deepfake detection system running on your machine.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Quick Start (3 minutes)](#quick-start)
3. [Development Setup](#development-setup)
4. [Docker Installation](#docker-installation)
5. [GPU Setup](#gpu-setup)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum

- **OS**: Windows 10+, macOS 10.14+, Linux (Ubuntu 18.04+)
- **RAM**: 8GB
- **Disk**: 5GB (model + datasets)
- **Python**: 3.8 - 3.11

### Recommended

- **GPU**: NVIDIA RTX 3060+ / A100 (CUDA 11.8+)
- **RAM**: 16GB+
- **Disk**: 20GB+ (for full training datasets)
- **CPU**: 8-core Intel/AMD

---

## Quick Start (3 minutes)

### Step 1: Clone Repository

```bash
git clone https://github.com/aasiya-deepfake-detection.git
cd deepfake-detection
```

### Step 2: Create Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

*Expected time: 5-10 minutes depending on internet*

### Step 4: Download Pretrained Model

```bash
python scripts/download_model.py
```

This downloads the trained model (~2.1 GB) to `models/deepfake_detector_v2.pth`

### Step 5: Run Streamlit App

```bash
streamlit run app/app.py
```

**Output:**
```
You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Open the URL in your browser and start detecting deepfakes! 🎉

---

## Development Setup

For contributors and those training models from scratch.

### Step 1: Clone & Setup

```bash
git clone https://github.com/aasiya-deepfake-detection.git
cd deepfake-detection
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### Step 2: Install Dev Dependencies

```bash
pip install -r requirements.txt
pip install -e .  # Install package in development mode
```

### Step 3: Verify Installation

```bash
# Check PyTorch
python -c "import torch; print(f'PyTorch: {torch.__version__}')"

# Check GPU availability
python -c "import torch; print(f'GPU Available: {torch.cuda.is_available()}')"

# Run tests
pytest tests/ -v
```

### Step 4: Set Up Pre-Commit Hooks (Optional)

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml file in root
cat > .pre-commit-config.yaml << EOF
repos:
  - repo: https://github.com/psf/black
    rev: 23.9.1
    hooks:
      - id: black
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
EOF

# Install hooks
pre-commit install
```

### Step 5: Download Datasets (For Training)

```bash
# FaceForensics++ (requires login)
python scripts/download_datasets.py --dataset forensics

# DFDC (Kaggle - requires API key)
pip install kaggle
kaggle competitions download -c deepfake-detection-challenge
python scripts/download_datasets.py --dataset dfdc

# Celeb-DF
python scripts/download_datasets.py --dataset celeb_df
```

---

## Docker Installation

### Prerequisites

- Docker 20.10+ ([Install Docker](https://docs.docker.com/get-docker/))
- Docker Compose 2.0+ (usually bundled with Docker Desktop)

### Build & Run

```bash
# Build image
docker build -f docker/Dockerfile -t deepfake-detector:latest .

# Run Streamlit app
docker run -p 8501:8501 deepfake-detector:latest

# Run with volume mount (for persistent uploads)
docker run -p 8501:8501 \
  -v $(pwd)/uploads:/app/uploads \
  deepfake-detector:latest
```

### Using Docker Compose

```bash
# Start all services (app + API + Redis cache)
docker-compose -f docker/docker-compose.yml up

# Run in background
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

### Docker Commands Reference

```bash
# List running containers
docker ps

# Stop container
docker stop <container_id>

# View logs
docker logs <container_id>

# Access shell
docker exec -it <container_id> /bin/bash

# Remove image
docker rmi deepfake-detector:latest
```

---

## GPU Setup

### NVIDIA GPU (Recommended)

#### Step 1: Install NVIDIA CUDA Toolkit

**Ubuntu:**
```bash
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-repo-ubuntu2204_12.2.0-1_amd64.deb
sudo dpkg -i cuda-repo-ubuntu2204_12.2.0-1_amd64.deb
sudo apt-get update
sudo apt-get install cuda-toolkit-12-2
```

**Windows/macOS:**
Visit [NVIDIA CUDA Downloads](https://developer.nvidia.com/cuda-downloads)

#### Step 2: Verify CUDA Installation

```bash
nvcc --version
nvidia-smi
```

Expected output:
```
NVIDIA-SMI 535.xx.xx    Driver Version: 535.xx.xx    CUDA Version: 12.2
```

#### Step 3: Install GPU-Accelerated PyTorch

```bash
# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### Step 4: Verify GPU Access

```bash
python -c "
import torch
print(f'GPU Available: {torch.cuda.is_available()}')
print(f'Device Count: {torch.cuda.device_count()}')
print(f'Device Name: {torch.cuda.get_device_name(0)}')
"
```

### AMD GPU (ROCm)

```bash
# Install ROCm
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm5.7

# Verify
python -c "import torch; print(torch.cuda.is_available())"
```

### Apple Silicon (M1/M2/M3)

```bash
# Install PyTorch with MPS (Metal Performance Shaders)
pip install torch torchvision torchaudio

# Verify
python -c "
import torch
print(f'MPS Available: {torch.backends.mps.is_available()}')
print(f'Built with MPS: {torch.backends.mps.is_built()}')
"
```

---

## Troubleshooting

### Installation Issues

#### 1. **ModuleNotFoundError: No module named 'torch'**

**Solution:**
```bash
pip install --upgrade pip
pip install torch torchvision torchaudio
```

#### 2. **CUDA/GPU Not Detected**

**Check installation:**
```bash
nvidia-smi  # Should show GPU details
python -c "import torch; print(torch.cuda.is_available())"  # Should be True
```

**Solution:**
```bash
# Reinstall with correct CUDA version
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

#### 3. **Out of Memory (OOM) Error**

**Solution:**
- Reduce batch size in `models/config.yaml`: `batch_size: 16` → `batch_size: 8`
- Use CPU: Set `device: cpu` in config
- Reduce frame count: `num_frames: 30` → `num_frames: 15`

#### 4. **dlib Installation Fails**

**macOS:**
```bash
brew install cmake
pip install dlib
```

**Linux:**
```bash
sudo apt-get install cmake
pip install dlib
```

**Windows (Pre-built wheel):**
```bash
pip install dlib
# If fails, use: pip install cmake
```

#### 5. **Face Detection (MTCNN) Download Issues**

**Solution:**
```python
import mtcnn
# Force re-download weights
mtcnn.get_weights_path()
```

### Runtime Issues

#### 6. **Streamlit "Address already in use" Error**

**Solution:**
```bash
# Use different port
streamlit run app/app.py --server.port 8502

# Or kill existing process
lsof -ti:8501 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :8501   # Windows
```

#### 7. **Model Download Fails**

**Solution:**
```bash
# Manual download via Google Drive/Hugging Face
wget https://huggingface.co/aasiya/deepfake-detector/resolve/main/deepfake_detector_v2.pth \
  -O models/deepfake_detector_v2.pth
```

#### 8. **Slow Inference / Frame Processing**

**Solutions:**
- Enable GPU: Set `device: cuda`
- Reduce resolution: `frame_size: 224` → `frame_size: 128`
- Reduce frame count: Extract fewer frames
- Use batch processing

### Environment Issues

#### 9. **Virtual Environment Activation Fails**

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
which python  # Verify activation
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 10. **OpenCV Issues**

**Solution:**
```bash
# Reinstall OpenCV
pip uninstall opencv-python opencv-contrib-python
pip install opencv-python opencv-contrib-python
```

---

## Verification Checklist

After installation, verify everything works:

```bash
# ✅ Virtual environment activated
which python  # Should show venv path

# ✅ Dependencies installed
pip list | grep torch

# ✅ PyTorch & GPU ready
python -c "import torch; print(f'GPU: {torch.cuda.is_available()}')"

# ✅ Computer vision libraries
python -c "import cv2, mtcnn; print('CV2 & MTCNN OK')"

# ✅ Streamlit functional
streamlit run app/app.py  # Should launch

# ✅ Model weights available
ls -lh models/deepfake_detector_v2.pth

# ✅ Tests pass
pytest tests/ -q
```

---

## Next Steps

✅ Installation complete! Now:

1. **Try the Streamlit App**: `streamlit run app/app.py`
2. **Test Inference**: See [README.md](README.md#usage-examples)
3. **Train Your Own Model**: See [Training Guide](docs/TRAINING.md)
4. **Deploy to Cloud**: See [Deployment Guide](docs/DEPLOYMENT.md)

---

## Getting Help

- 🐛 **Bug Reports**: Open an issue on GitHub
- 💬 **Questions**: Check [Discussion Board](https://github.com/aasiya-deepfake-detection/discussions)
- 📧 **Contact**: your-email@example.com

---

**Last Updated**: January 2025
