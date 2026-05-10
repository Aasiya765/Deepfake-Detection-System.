# ⚡ Quick Start Guide

## 🚀 5-Minute Setup

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/deepfake-detection.git
cd deepfake-detection

# Create environment
conda create -n deepfake python=3.10 -y
conda activate deepfake

# Install dependencies
pip install -r requirements.txt
```

### 2. Download Pre-trained Model

```bash
# Option A: Using script
bash scripts/download_checkpoint.sh

# Option B: Manual download from HuggingFace
# https://huggingface.co/yourusername/deepfake-detector
```

### 3. Run Demo

```bash
# Start Streamlit app
streamlit run app/streamlit_app.py

# Opens at http://localhost:8501
```

---

## 📖 Common Commands

### Running the App

```bash
# Streamlit (Web UI)
streamlit run app/streamlit_app.py

# FastAPI (REST API)
python app/api.py

# Jupyter Notebook
jupyter notebook notebooks/
```

### Training

```bash
# From scratch
python -m src.training.trainer \
  --config configs/training.yaml \
  --epochs 50 \
  --batch_size 32

# Resume from checkpoint
python -m src.training.trainer \
  --config configs/training.yaml \
  --resume checkpoints/last.pth \
  --epochs 100

# Multi-GPU training
python -m torch.distributed.launch \
  --nproc_per_node 2 \
  -m src.training.trainer \
  --config configs/training.yaml \
  --distributed
```

### Evaluation

```bash
# Test on dataset
python -m src.training.trainer \
  --eval \
  --checkpoint checkpoints/best_model.pth \
  --test_dir data/processed/test/

# Generate predictions
python -m src.inference.predict \
  --video data/sample/video.mp4 \
  --checkpoint checkpoints/best_model.pth \
  --output results/prediction.json \
  --heatmap
```

### Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Specific test file
pytest tests/test_models.py -v

# Run with live output
pytest -s
```

### Code Quality

```bash
# Format code
black src/ app/ tests/

# Check style
flake8 src/ app/ tests/

# Type checking
mypy src/ app/ tests/

# All-in-one
make format lint typecheck
```

---

## 🐳 Docker Commands

### Build Image

```bash
docker build -t deepfake-detector:1.0 .
```

### Run Container

```bash
# Streamlit
docker run -p 8501:8501 deepfake-detector:1.0

# With GPU
docker run --gpus all -p 8501:8501 deepfake-detector:1.0

# With volume mounts
docker run \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/results:/app/results \
  deepfake-detector:1.0
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

---

## 🔍 Debugging

### Enable Verbose Logging

```bash
# In your script
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check GPU Status

```python
import torch
print(torch.cuda.is_available())  # Check if GPU available
print(torch.cuda.get_device_name(0))  # GPU name
print(torch.cuda.memory_allocated() / 1e9)  # Memory used (GB)
```

### Profile Model Performance

```python
from torch.profiler import profile, record_function

with profile(activities=[...]) as prof:
    output = model(input_batch)

prof.key_averages().table(sort_by="cpu_time_total", row_limit=10)
```

### Visualize Model Architecture

```python
from torchviz import make_dot

# Generate computation graph
model = CNNLSTM()
x = torch.randn(1, 30, 3, 224, 224)
y = model(x)
make_dot(y, params=dict(model.named_parameters())).render("model_architecture")
```

---

## 📊 Monitor Training

### Using TensorBoard

```bash
# During training
tensorboard --logdir=runs/

# In browser
# http://localhost:6006
```

### Using Weights & Biases

```python
import wandb

wandb.init(project="deepfake-detection")

# In training loop
wandb.log({"loss": loss, "accuracy": acc})

wandb.finish()
```

---

## 🎯 Inference Examples

### Python API

```python
from src.models import CNNLSTM
from src.inference import DeepfakeDetector
import cv2

# Load model
detector = DeepfakeDetector(
    model_path='checkpoints/best_model.pth',
    device='cuda'
)

# Predict on video
result = detector.predict(
    video_path='video.mp4',
    return_heatmap=True,
    confidence_threshold=0.5
)

print(f"Prediction: {result['label']}")
print(f"Confidence: {result['confidence']:.2%}")
```

### REST API

```bash
# Start API
python app/api.py

# Upload video
curl -X POST "http://localhost:8000/predict" \
  -F "file=@video.mp4"

# Response
{
  "label": "fake",
  "confidence": 0.943,
  "processing_time": 3.2,
  "heatmap_url": "/heatmaps/result_123.png"
}
```

### Batch Processing

```python
from pathlib import Path
from src.inference import DeepfakeDetector

detector = DeepfakeDetector('checkpoints/best_model.pth')

# Process all videos in directory
video_dir = Path('data/videos/')
results = []

for video_file in video_dir.glob('*.mp4'):
    result = detector.predict(str(video_file))
    results.append({
        'file': video_file.name,
        'label': result['label'],
        'confidence': result['confidence']
    })
    
# Save results
import json
with open('results.json', 'w') as f:
    json.dump(results, f, indent=2)
```

---

## 📁 Project Structure Quick Ref

```
deepfake-detection/
├── app/                    # Deployment apps
│   ├── streamlit_app.py    # Main web app
│   └── api.py              # REST API
├── src/                    # Source code
│   ├── models/             # Model architectures
│   ├── data/               # Data loading & preprocessing
│   ├── training/           # Training logic
│   └── explainability/     # Grad-CAM, etc.
├── configs/                # Configuration files
├── checkpoints/            # Model weights
├── data/                   # Datasets
├── notebooks/              # Jupyter notebooks
├── tests/                  # Unit tests
├── results/                # Output results
└── docs/                   # Documentation
```

---

## 🆘 Troubleshooting

### CUDA Out of Memory

```bash
# Solution 1: Reduce batch size
--batch_size 16  # Instead of 32

# Solution 2: Reduce number of frames
num_frames=20  # Instead of 30

# Solution 3: Use smaller model
--backbone efficientnet_b3  # Instead of b4

# Solution 4: Enable gradient checkpointing
gradient_checkpointing=True
```

### Model Not Improving

```bash
# Check learning rate
# Try: 1e-3, 5e-4, 1e-4, 5e-5

# Check data quality
# Verify face detection works on your data

# Check data augmentation
# Reduce augmentation probability if too aggressive

# Check class balance
# Use weighted loss if imbalanced
```

### Slow Inference

```bash
# Profile inference
python -m cProfile -s cumtime app/api.py

# Use smaller model
model = SimpleConvLSTM()  # Faster, smaller

# Reduce number of frames
num_frames = 20  # Instead of 30

# Quantize model
from torch.quantization import quantize_dynamic
quantized_model = quantize_dynamic(model, {nn.LSTM, nn.Linear})
```

### Face Detection Failures

```python
# Check detection confidence
detector = DeepfakeDetector(detection_confidence=0.90)

# Use alternative detector
detector = DeepfakeDetector(face_detector='dlib')  # Instead of MTCNN

# Manual face region
# Provide pre-cropped faces instead
```

---

## 📚 Additional Resources

- **Tutorials**: `/docs/tutorials/`
- **FAQ**: `/docs/FAQ.md`
- **Papers**: `/docs/references.md`
- **Examples**: `/notebooks/`

---

## 💬 Getting Help

1. **Check Docs**: Read ARCHITECTURE.md, DATASETS.md
2. **Search Issues**: GitHub Issues & Discussions
3. **Create Issue**: Provide error logs, reproducible example
4. **Email**: aasiya@example.com

---

## ✅ Checklist Before Deployment

- [ ] Model checkpoint exists
- [ ] All dependencies installed
- [ ] GPU drivers updated
- [ ] Test run successful
- [ ] Inference time acceptable
- [ ] Security validation passed
- [ ] Model trained on clean data
- [ ] Results match expected performance

---

*Happy Inferencing! 🚀*
