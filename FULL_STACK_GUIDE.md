# 🚀 Complete Full-Stack Deepfake Detection Setup & Running Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
   ┌────▼─────┐        ┌────▼──────┐      ┌────▼──────┐
   │  React   │        │ Streamlit  │      │  Jupyter  │
   │  (3000)  │        │  (8501)    │      │  (8888)   │
   └────┬─────┘        └────┬──────┘      └────┬──────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                    ┌───────▼────────┐
                    │  FastAPI API   │
                    │  (8000)        │
                    └───────┬────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼──────┐      ┌────▼──────┐      ┌────▼──────┐
   │  PyTorch  │      │  SQLite   │      │  Uploads  │
   │  Model    │      │  Database │      │  Storage  │
   └───────────┘      └───────────┘      └───────────┘
```

---

## 📋 Prerequisites

### System Requirements
- **OS**: Linux, macOS, or Windows
- **Python**: 3.8+ (3.10 recommended)
- **Node.js**: 16+ (18 LTS recommended)
- **RAM**: 8GB minimum (16GB recommended for GPU inference)
- **Disk**: 20GB+ (for model, datasets, results)

### GPU Setup (Optional but Recommended)
```bash
# NVIDIA GPU
nvidia-smi  # Check GPU availability
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# CPU-only
pip install torch torchvision torchaudio
```

---

## 🔧 Installation Steps

### Step 1: Clone & Setup Main Project

```bash
# Clone repository
git clone https://github.com/yourusername/deepfake-detection.git
cd deepfake-detection

# Create Python virtual environment
conda create -n deepfake python=3.10 -y
conda activate deepfake

# Install Python dependencies
pip install -r requirements.txt
```

### Step 2: Setup React Frontend

```bash
# Navigate to frontend directory (create if doesn't exist)
cd ..
npx create-react-app deepfake-detector-frontend
cd deepfake-detector-frontend

# Copy files from outputs
cp ../deepfake-detection/outputs/package.json .
cp ../deepfake-detection/outputs/App.jsx src/

# Install dependencies
npm install
```

### Step 3: Download/Setup Model Checkpoint

```bash
cd ../deepfake-detection

# Option A: Download from HuggingFace
# wget https://huggingface.co/yourusername/deepfake-detector/...

# Option B: Create dummy checkpoint for testing
mkdir -p checkpoints
python -c "
import torch
from src.models import CNNLSTM

model = CNNLSTM(num_classes=2, backbone='efficientnet_b4', pretrained=True)
torch.save(model.state_dict(), 'checkpoints/best_model.pth')
print('✅ Dummy checkpoint created for testing')
"
```

### Step 4: Environment Configuration

Create `.env` file in deepfake-detection directory:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# Model Configuration
MODEL_PATH=checkpoints/best_model.pth
DEVICE=cuda  # or cpu

# Database
DATABASE_URL=sqlite:///./deepfake_detection.db

# Uploads
MAX_FILE_SIZE=500000000
UPLOAD_DIR=uploads

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs
```

Create `.env.local` in deepfake-detector-frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_API_TIMEOUT=30000
REACT_APP_MAX_FILE_SIZE=500000000
REACT_APP_ENVIRONMENT=development
```

---

## 🚀 Running the Full Stack

### Option 1: All in One Docker Compose (Recommended)

```bash
cd deepfake-detection

# Build and start all services
docker-compose up -d

# Services will be available at:
# - React Frontend: http://localhost:3000
# - Streamlit App: http://localhost:8501
# - FastAPI Backend: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379
# - TensorBoard: http://localhost:6006

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 2: Manual Startup (Development)

#### Terminal 1: FastAPI Backend

```bash
cd deepfake-detection

# Activate environment
conda activate deepfake

# Run API server
python -m uvicorn app.fastapi_backend:app --host 0.0.0.0 --port 8000 --reload

# or
python app/fastapi_backend.py

# Check health
curl http://localhost:8000/health
```

**Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
INFO:     Model loaded successfully on cuda
```

#### Terminal 2: React Frontend

```bash
cd deepfake-detector-frontend

# Start development server
npm start

# Automatically opens browser at http://localhost:3000
# Hot reload enabled for development
```

**Output:**
```
Compiled successfully!

You can now view deepfake-detector-frontend in the browser.

  http://localhost:3000
```

#### Terminal 3: Streamlit App (Optional)

```bash
cd deepfake-detection

# Run Streamlit app
streamlit run app/streamlit_app.py

# Opens at http://localhost:8501
```

**Output:**
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

### Option 3: Using Process Manager (PM2)

```bash
# Install PM2
npm install -g pm2

# Create ecosystem.config.js in project root
cat > ecosystem.config.js << 'EOF'
module.exports = {
  apps: [
    {
      name: "fastapi",
      script: "python",
      args: "-m uvicorn app.fastapi_backend:app --host 0.0.0.0 --port 8000",
      cwd: "./deepfake-detection",
      env: { NODE_ENV: "production" }
    },
    {
      name: "react",
      script: "npm",
      args: "start",
      cwd: "./deepfake-detector-frontend",
      env: { NODE_ENV: "development" }
    },
    {
      name: "streamlit",
      script: "streamlit",
      args: "run app/streamlit_app.py",
      cwd: "./deepfake-detection",
    }
  ]
};
EOF

# Start all
pm2 start ecosystem.config.js

# Monitor
pm2 monit

# Stop all
pm2 stop all
```

---

## 🧪 Testing the Setup

### 1. Health Checks

```bash
# API Health
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","device":"cuda","model_loaded":true,"gpu_available":true}

# React Health (should return HTML)
curl http://localhost:3000

# Streamlit (should return HTML)
curl http://localhost:8501
```

### 2. Test Image Upload

```bash
# Create test image
curl -X POST "http://localhost:8000/predict/image" \
  -F "file=@sample_image.jpg"

# Response:
# {
#   "success": true,
#   "prediction": "real",
#   "confidence": 0.95,
#   "analysis_id": "abc123..."
# }
```

### 3. Test Video Upload

```bash
curl -X POST "http://localhost:8000/predict/video" \
  -F "file=@sample_video.mp4"
```

### 4. Test History Endpoint

```bash
curl http://localhost:8000/history?limit=10

# Response:
# {
#   "total": 10,
#   "analyses": [...]
# }
```

### 5. Test Analytics

```bash
curl http://localhost:8000/stats

# Response:
# {
#   "total_analyses": 100,
#   "real_count": 60,
#   "fake_count": 40,
#   "real_percentage": 60.0,
#   "fake_percentage": 40.0
# }
```

---

## 📊 Access Points

### React Dashboard
- **URL**: http://localhost:3000
- **Features**:
  - Upload interface (video/image)
  - Analysis history
  - Analytics dashboard
  - Settings
  - Dark mode

### Streamlit App
- **URL**: http://localhost:8501
- **Features**:
  - Video upload & analysis
  - Image upload & analysis
  - Batch processing
  - Analytics

### FastAPI Backend
- **API URL**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc (Alternative docs)
- **Endpoints**:
  - `POST /predict/video` - Analyze video
  - `POST /predict/image` - Analyze image
  - `GET /history` - Get analysis history
  - `GET /stats` - Get statistics
  - `GET /analysis/{id}` - Get specific analysis

---

## 🔒 Production Deployment

### 1. Build React for Production

```bash
cd deepfake-detector-frontend

# Create optimized build
npm run build

# Output in build/ folder (~3-5MB gzipped)
```

### 2. Deploy Frontend to Vercel

```bash
npm install -g vercel

# Deploy
vercel --prod

# Or connect GitHub repo for auto-deployment
```

### 3. Deploy Backend to Cloud

#### AWS EC2

```bash
# SSH into instance
ssh -i key.pem ubuntu@instance-ip

# Clone repo
git clone https://github.com/yourusername/deepfake-detection.git
cd deepfake-detection

# Setup environment
conda create -n deepfake python=3.10
conda activate deepfake
pip install -r requirements.txt

# Run with gunicorn
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.fastapi_backend:app
```

#### Google Cloud Run

```bash
# Build Docker image
docker build -t gcr.io/project-id/deepfake-detector .

# Push to GCR
docker push gcr.io/project-id/deepfake-detector

# Deploy
gcloud run deploy deepfake-detector --image gcr.io/project-id/deepfake-detector --platform managed
```

#### Heroku

```bash
# Login
heroku login

# Create app
heroku create your-app-name

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

### 4. Production Environment Variables

```bash
# Backend .env
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=false
MODEL_PATH=/app/checkpoints/best_model.pth
DATABASE_URL=postgresql://user:pass@db-host/dbname
UPLOAD_DIR=/mnt/uploads
LOG_LEVEL=WARNING
CORS_ORIGINS=https://yourdomain.com

# Frontend .env.production
REACT_APP_API_URL=https://api.yourdomain.com
REACT_APP_ENVIRONMENT=production
```

---

## 🐛 Troubleshooting

### Issue: Port Already in Use

```bash
# Find process using port
lsof -i :8000  # FastAPI
lsof -i :3000  # React
lsof -i :8501  # Streamlit

# Kill process
kill -9 <PID>

# Or use different port
python app/fastapi_backend.py --port 8001
npm start --port 3001
streamlit run app/streamlit_app.py --server.port 8502
```

### Issue: Model Not Loading

```bash
# Check checkpoint exists
ls -lh checkpoints/best_model.pth

# Check GPU availability
python -c "import torch; print(torch.cuda.is_available())"

# Test model loading
python -c "
from src.models import CNNLSTM
import torch
model = CNNLSTM()
print('✅ Model loaded successfully')
"
```

### Issue: React Can't Connect to API

```bash
# Check if API is running
curl http://localhost:8000/health

# Check CORS headers
curl -i http://localhost:8000/health

# Update API URL in React
# File: .env.local
REACT_APP_API_URL=http://localhost:8000
```

### Issue: Database Locked

```bash
# Reset database
rm deepfake_detection.db

# Recreate on next run
python -c "from app.fastapi_backend import Base, engine; Base.metadata.create_all(bind=engine)"
```

### Issue: Out of Memory

```bash
# Reduce batch size in training_config.yaml
batch_size: 16  # Instead of 32

# Reduce number of frames
num_frames: 20  # Instead of 30

# Use smaller model
backbone: "efficientnet_b0"  # Instead of b4
```

---

## 📈 Performance Monitoring

### Monitor API Requests

```bash
# View FastAPI logs
tail -f logs/api.log

# Monitor with top
top -p $(pgrep -f fastapi)

# Monitor GPU (if using CUDA)
watch nvidia-smi
```

### Monitor React Build

```bash
# Check bundle size
npm run build
npm install -g serve
serve -s build
# View at http://localhost:3000
```

### Database Stats

```bash
# SQLite database size
ls -lh deepfake_detection.db

# Query stats
sqlite3 deepfake_detection.db "SELECT COUNT(*) as total_analyses FROM analyses;"
```

---

## 🔄 Continuous Development

### Hot Reload (Development Only)

**React**: Changes automatically reload
```bash
# Save file → Browser auto-updates
```

**FastAPI**: With `--reload` flag
```bash
python -m uvicorn app.fastapi_backend:app --reload
```

**Streamlit**: Automatic rerun
```bash
# Save file → App reruns automatically
```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes
git add .
git commit -m "feat: add new feature"

# Push and create PR
git push origin feature/new-feature

# After merge, deploy
git checkout main
git pull
docker-compose up -d --build
```

---

## 📚 File Locations Reference

```
deepfake-detection/
├── app/
│   ├── fastapi_backend.py        ← API Server (Port 8000)
│   ├── streamlit_app.py          ← Streamlit (Port 8501)
│   └── api.py                    ← Alternative API file
├── src/
│   └── models/
│       └── cnn_lstm.py           ← Model definition
├── checkpoints/
│   └── best_model.pth            ← Model weights
├── uploads/                      ← Uploaded files
├── logs/                         ← Log files
└── docker-compose.yml            ← Container orchestration

deepfake-detector-frontend/       ← React Frontend (Port 3000)
├── src/
│   ├── App.jsx
│   ├── components/
│   ├── pages/
│   ├── services/
│   │   └── api.js                ← API client
│   └── store/
│       └── appStore.js           ← State management
├── public/
├── .env.local                    ← Frontend config
└── package.json
```

---

## ✅ Deployment Checklist

- [ ] Model checkpoint downloaded/generated
- [ ] All dependencies installed
- [ ] Environment variables configured
- [ ] Database created
- [ ] API health check passes
- [ ] React build succeeds
- [ ] All endpoints tested locally
- [ ] Docker builds successfully
- [ ] CORS configured for production domain
- [ ] SSL certificate configured (HTTPS)
- [ ] Monitoring/logging setup
- [ ] Backup strategy in place

---

## 🎉 You're Ready!

Your complete deepfake detection system is now running with:

✅ **FastAPI Backend** (Model inference)
✅ **React Frontend** (Beautiful dashboard)
✅ **Streamlit App** (Alternative interface)
✅ **SQLite Database** (Analytics storage)
✅ **Full-stack deployment** (Docker-ready)

---

**Start with:**
```bash
# Option 1: Docker (recommended)
docker-compose up -d

# Option 2: Manual (development)
# Terminal 1
python app/fastapi_backend.py

# Terminal 2
cd deepfake-detector-frontend && npm start

# Terminal 3 (optional)
streamlit run app/streamlit_app.py
```

Access at:
- **React**: http://localhost:3000
- **API**: http://localhost:8000
- **Streamlit**: http://localhost:8501

🚀 **Happy Detecting!**
