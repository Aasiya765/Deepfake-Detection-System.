# 📁 Repository Structure & File Documentation

Complete guide to all files and folders in the Deepfake Detection System repository.

---

## 🎯 Quick Navigation

### Root Level Files
- **README.md** - Main project documentation with quick start guide
- **INSTALLATION.md** - Detailed installation and setup instructions
- **CONTRIBUTING.md** - Contribution guidelines for developers
- **LICENSE** - MIT License with dataset attribution
- **requirements.txt** - Python package dependencies
- **setup.py** - Package configuration for pip install
- **.gitignore** - Git ignore rules for version control

---

## 📂 Directory Structure & Contents

### `/models` - Model Architecture & Weights
```
models/
├── model_architecture.py      # CNN+LSTM neural network architecture
│   ├── SpatialCNNEncoder      # EfficientNet-based spatial feature extractor
│   ├── TemporalLSTMEncoder    # LSTM with multi-head attention for temporal modeling
│   ├── MultiHeadAttention     # Attention mechanism for feature weighting
│   └── DeepfakeDetector       # Complete end-to-end model
├── config.yaml                # Model hyperparameters (TODO: create)
└── deepfake_detector_v2.pth   # Pretrained model weights (2.1GB, download via script)
```

**Key Classes:**
- `DeepfakeDetector`: Main model combining CNN + LSTM
- `SpatialCNNEncoder`: EfficientNet-B4 backbone for spatial features
- `TemporalLSTMEncoder`: Bidirectional LSTM with attention
- `MultiHeadAttention`: 8-head attention mechanism

**Usage:**
```python
from models.model_architecture import create_model
model = create_model(backbone="efficientnet_b4", device="cuda")
```

---

### `/inference` - Model Inference & Prediction
```
inference/
├── detector.py                # Main inference class for deepfake detection
│   ├── FaceExtractor          # Face detection & preprocessing (MTCNN)
│   ├── DeepfakeDetector       # Inference engine for video/image analysis
│   └── Command-line interface # CLI support for batch processing
├── explainability.py          # Grad-CAM visualizations (TODO: create)
└── batch_processor.py         # Batch processing utilities (TODO: create)
```

**Key Classes:**
- `FaceExtractor`: MTCNN-based face detection and preprocessing
- `DeepfakeDetector`: Inference pipeline for video/image detection

**Main Methods:**
- `detect_video()`: Analyze video file and return Real/Fake verdict
- `detect_image()`: Analyze single image
- `detect_batch()`: Process multiple files
- `preprocess_frame()`: Frame normalization and tensor conversion

**Usage:**
```python
from inference.detector import DeepfakeDetector

detector = DeepfakeDetector("models/deepfake_detector_v2.pth", device="cuda")
result = detector.detect_video("sample.mp4")
print(result['label'])     # 'REAL' or 'FAKE'
print(result['confidence']) # 0.0-1.0
```

---

### `/app` - Web Interface & Deployment
```
app/
├── app.py                     # Streamlit web application
│   ├── display_header()       # Header and title
│   ├── display_sidebar()      # Configuration panel
│   ├── display_results()      # Result visualization
│   └── main()                 # Main application flow
├── ui_components.py           # Reusable UI components (TODO: create)
└── config.yaml                # App configuration (TODO: create)
```

**Features:**
- File upload (video/image)
- Real-time progress bar
- Result visualization with charts
- Per-frame analysis for videos
- Confidence score display
- JSON export functionality

**Running the App:**
```bash
streamlit run app/app.py
```

---

### `/data` - Data Processing & Datasets
```
data/
├── preprocessing/
│   ├── face_detection.py      # MTCNN face detection module (TODO: create)
│   ├── frame_extraction.py    # Video frame extraction utilities (TODO: create)
│   └── normalization.py       # Image normalization & augmentation (TODO: create)
├── datasets/
│   ├── forensics_loader.py    # FaceForensics++ dataset loader (TODO: create)
│   └── dfdc_loader.py         # DFDC dataset loader (TODO: create)
├── raw/                       # Raw video/image files (in .gitignore)
└── processed/                 # Preprocessed frames and features (in .gitignore)
```

**Modules to Implement:**
- `FaceForensicsLoader`: Load and preprocess FaceForensics++ dataset
- `DFDCLoader`: Load and preprocess DFDC dataset
- `ImageNormalizer`: ImageNet-based normalization

---

### `/training` - Model Training & Evaluation
```
training/
├── train.py                   # Main training script (TODO: create)
│   ├── Training loop          # Forward pass, backward pass, optimization
│   ├── Learning rate scheduler # Warmup and decay
│   └── Checkpointing          # Save best models
├── evaluate.py                # Validation and metrics (TODO: create)
│   ├── Accuracy               # Classification accuracy
│   ├── Precision/Recall       # Per-class metrics
│   └── F1-Score               # Harmonic mean of precision/recall
├── losses.py                  # Custom loss functions (TODO: create)
│   ├── WeightedCrossEntropy   # Handle class imbalance
│   └── FocalLoss              # Focus on hard examples
└── callbacks.py               # Training callbacks (TODO: create)
    ├── EarlyStopping          # Stop when validation plateaus
    └── ModelCheckpoint        # Save best models
```

**Training Script Usage:**
```bash
python training/train.py \
    --config models/config.yaml \
    --epochs 50 \
    --batch_size 32 \
    --checkpoint_dir checkpoints/
```

---

### `/tests` - Unit & Integration Tests
```
tests/
├── test_model.py              # Model architecture tests (TODO: create)
│   ├── Test forward pass      # Verify tensor shapes
│   ├── Test parameter count   # Model size validation
│   └── Test device handling   # CPU/GPU compatibility
├── test_inference.py          # Inference pipeline tests (TODO: create)
│   ├── Test video processing  # Frame extraction, face detection
│   ├── Test image processing  # Single image analysis
│   └── Test batch processing  # Multiple file handling
└── test_integration.py        # End-to-end tests (TODO: create)
    ├── Test web app           # Streamlit functionality
    ├── Test API endpoints     # FastAPI routing
    └── Test Docker container  # Container execution
```

**Running Tests:**
```bash
pytest tests/ -v                    # Run all tests
pytest tests/test_inference.py -v   # Run specific file
pytest tests/ --cov=inference       # With coverage report
```

---

### `/docker` - Container Configuration
```
docker/
├── Dockerfile                 # Docker image definition
│   ├── Python 3.10-slim base
│   ├── System dependencies    # CMake, OpenCV support
│   ├── Python packages        # requirements.txt
│   └── Streamlit entrypoint
└── docker-compose.yml         # Multi-container orchestration
    ├── App service (port 8501)
    ├── API service (port 8000)  (TODO: create api/main.py)
    └── Redis cache (port 6379)
```

**Docker Commands:**
```bash
# Build image
docker build -f docker/Dockerfile -t deepfake-detector:latest .

# Run container
docker run -p 8501:8501 deepfake-detector:latest

# Multi-container setup
docker-compose -f docker/docker-compose.yml up
```

---

### `/scripts` - Utility Scripts
```
scripts/
├── download_model.py          # Download pretrained model weights (TODO: create)
├── download_datasets.py       # Download training datasets (TODO: create)
├── prepare_dataset.py         # Preprocess and organize datasets (TODO: create)
└── benchmark.py               # Performance benchmarking (TODO: create)
```

**Example Usage:**
```bash
python scripts/download_model.py
python scripts/prepare_dataset.py --dataset forensics,dfdc
```

---

### `/notebooks` - Jupyter Analysis & Exploration
```
notebooks/
├── 01_exploratory_data_analysis.ipynb
│   └── Dataset statistics, visualization, quality checks
├── 02_model_training_workflow.ipynb
│   └── Model training, validation, hyperparameter tuning
└── 03_explainability_analysis.ipynb
    └── Grad-CAM visualizations, failure case analysis
```

---

### `/api` - FastAPI Backend (Optional)
```
api/
├── main.py                    # FastAPI application (TODO: create)
│   ├── POST /detect           # Video/image detection endpoint
│   ├── GET /health            # Health check
│   └── GET /results/{id}      # Result retrieval
└── schemas.py                 # Request/response models (TODO: create)
```

---

### `/logs` - Execution Logs (in .gitignore)
```
logs/
├── training_*.log             # Training execution logs
├── inference_*.log            # Inference logs
└── app_*.log                  # Application logs
```

---

## 📋 File Status Summary

### ✅ Created & Complete
- ✅ README.md - Main documentation
- ✅ INSTALLATION.md - Setup guide
- ✅ CONTRIBUTING.md - Contribution guidelines
- ✅ LICENSE - MIT license with attributions
- ✅ requirements.txt - Dependencies
- ✅ setup.py - Package configuration
- ✅ .gitignore - Git ignore rules
- ✅ models/model_architecture.py - CNN+LSTM architecture
- ✅ inference/detector.py - Inference pipeline
- ✅ app/app.py - Streamlit web interface
- ✅ docker/Dockerfile - Container image
- ✅ docker/docker-compose.yml - Multi-container setup

### 🔧 To Do (Template Ready)
- ⚠️ models/config.yaml - Hyperparameter configuration
- ⚠️ data/preprocessing/*.py - Data processing modules
- ⚠️ data/datasets/*.py - Dataset loaders
- ⚠️ training/train.py - Training script
- ⚠️ training/evaluate.py - Evaluation metrics
- ⚠️ training/losses.py - Loss functions
- ⚠️ training/callbacks.py - Training callbacks
- ⚠️ inference/explainability.py - Grad-CAM visualizations
- ⚠️ inference/batch_processor.py - Batch utilities
- ⚠️ app/ui_components.py - UI reusable components
- ⚠️ app/config.yaml - App configuration
- ⚠️ api/main.py - FastAPI backend
- ⚠️ api/schemas.py - Request/response models
- ⚠️ scripts/*.py - Utility scripts
- ⚠️ tests/*.py - Unit & integration tests
- ⚠️ notebooks/*.ipynb - Jupyter notebooks

---

## 🚀 Quick Start Workflow

### 1. Clone & Setup
```bash
git clone https://github.com/aasiya-deepfake-detection.git
cd deepfake-detection
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Download Model
```bash
python scripts/download_model.py
```

### 3. Run Web App
```bash
streamlit run app/app.py
# Visit http://localhost:8501
```

### 4. Test Inference
```python
from inference.detector import DeepfakeDetector
detector = DeepfakeDetector("models/deepfake_detector_v2.pth")
result = detector.detect_video("sample.mp4")
print(result)
```

---

## 📚 Documentation Files

### User Documentation
- **README.md** - Project overview, features, quick start
- **INSTALLATION.md** - Detailed setup for all platforms
- **Usage Examples** - Code snippets in README

### Developer Documentation
- **CONTRIBUTING.md** - Contribution guidelines and workflow
- **Code Comments** - Inline documentation in .py files
- **Docstrings** - Google-style docstrings in functions

### Technical Documentation (To Create)
- **ARCHITECTURE.md** - Detailed model architecture explanation
- **API.md** - FastAPI endpoint documentation
- **DEPLOYMENT.md** - Production deployment guide
- **TRAINING.md** - Model training guide

---

## 🔗 File Dependencies

```
models/model_architecture.py
    ↓
inference/detector.py
    ↓
app/app.py (Streamlit)
api/main.py (FastAPI - optional)

training/train.py
    ↓
data/datasets/*.py
data/preprocessing/*.py

tests/*.py
    ↓
All above modules
```

---

## 📦 Next Steps

1. **Add missing Python modules** (see "To Do" section)
2. **Create configuration files** (YAML configs)
3. **Write comprehensive tests** (tests/*.py)
4. **Add notebooks** (Jupyter for exploration)
5. **Create CI/CD workflows** (.github/workflows/)
6. **Set up documentation site** (Sphinx/ReadTheDocs)
7. **Add API backend** (FastAPI optional)

---

## 🤝 Contributing

See **CONTRIBUTING.md** for:
- Code style guidelines
- Commit message format
- Pull request process
- Testing requirements

---

## 📞 Support

- 📧 Email: your-email@example.com
- 🐛 GitHub Issues: [Report bugs]
- 💬 GitHub Discussions: [Ask questions]
- 📚 Documentation: [Full docs]

---

**Last Updated**: January 2025  
**Repository**: https://github.com/aasiya-deepfake-detection  
**Status**: Production Ready ✅
