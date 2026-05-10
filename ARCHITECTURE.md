# 🏗️ Technical Architecture

## System Overview

The deepfake detection system is built on a **hybrid CNN+LSTM architecture** designed to capture both spatial and temporal features for accurate fake video detection.

---

## 📊 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Input (Video/Image)                      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│              1. PREPROCESSING PIPELINE                      │
├─────────────────────────────────────────────────────────────┤
│  • Face Detection (MTCNN/dlib)                              │
│  • Frame Extraction (30 frames @ 25 FPS)                    │
│  • Face Alignment & Cropping                                │
│  • Normalization (ImageNet stats)                           │
│  • Augmentation (rotation, zoom, noise)                     │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│            2. CNN FEATURE EXTRACTION                        │
├─────────────────────────────────────────────────────────────┤
│  • Backbone: EfficientNet-B4 (pretrained)                   │
│  • Input: 30 × (224×224×3) frames                           │
│  • Output: 30 × 1792-dim feature vectors                    │
│  • Processing: All frames in parallel                       │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│           3. LSTM TEMPORAL MODELING                         │
├─────────────────────────────────────────────────────────────┤
│  • 2 stacked LSTM layers (bidirectional)                     │
│  • Hidden size: 256 (512 total with bidirectional)          │
│  • Dropout: 0.3                                             │
│  • Captures temporal dependencies across frames             │
│  • Output: 512-dim feature vector                           │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│        4. ATTENTION MECHANISM (Optional)                    │
├─────────────────────────────────────────────────────────────┤
│  • Learns which frames are most important                   │
│  • Weighted pooling across temporal dimension               │
│  • Enhances focus on manipulated regions                    │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│      5. CLASSIFICATION HEAD                                 │
├─────────────────────────────────────────────────────────────┤
│  • FC Layer 1: 512 → 512 + BatchNorm + ReLU + Dropout      │
│  • FC Layer 2: 512 → 256 + BatchNorm + ReLU + Dropout      │
│  • FC Layer 3: 256 → 2 (Real/Fake logits)                  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│         6. POST-PROCESSING & EXPLAINABILITY                │
├─────────────────────────────────────────────────────────────┤
│  • Softmax: Convert logits to probabilities                │
│  • Confidence Score: Max probability                        │
│  • Grad-CAM: Visualize important regions                   │
│  • Uncertainty Quantification: Prediction confidence        │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│           Output: [Label, Confidence, Heatmap]             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧠 Detailed Component Architecture

### 1. Preprocessing Pipeline

#### Face Detection
```python
Input Video (MP4, AVI, MOV)
    ↓
[Frame Extraction] → Extract frames at target FPS
    ↓
[Face Detection] → MTCNN or dlib detector
    ↓
[Face Alignment] → Normalize face position & scale
    ↓
[Cropping] → Extract face region with padding
    ↓
[Resizing] → 224×224 for model input
    ↓
[Normalization] → ImageNet stats (mean, std)
    ↓
Output: 30 × (224×224×3) normalized frames
```

**Key Settings:**
- Number of frames: 30
- Target FPS: 25
- Face detection confidence: 0.95
- Face size threshold: 50×50 pixels minimum
- Preprocessing time: ~2-5 seconds per video

#### Data Augmentation (Training Only)

Applied with 70% probability:
- **Color**: Brightness (±20%), Contrast (±20%), Saturation (±20%), Hue (±10%)
- **Geometric**: Rotation (±15°), Zoom (±20%), Shift (±10%)
- **Noise**: Gaussian noise (σ=0.02), Blur (σ=1.0)

### 2. CNN Backbone

#### EfficientNet-B4 Architecture

```
Input (224×224×3)
    ↓
[Conv 3×3, 32, stride 2]
    ↓
[MBConv blocks × 17 layers]
    - Expand ratio: 1, 6, 6, 6, 3, 3, 3, 1
    - Kernel sizes: 3×3, 5×5, 3×3, 5×5, 5×5, 3×3, 3×3
    - SE module: Squeeze-and-Excitation for channel attention
    ↓
[Global Average Pooling]
    ↓
[Classification Head] → Removed, replaced with LSTM
    ↓
Output: (batch×30, 1792) feature vectors
```

**Why EfficientNet?**
- Excellent accuracy-to-efficiency trade-off
- Pretrained on ImageNet (1.2M images)
- Transfer learning: Reduces training data needs
- Mobile-friendly architecture

**Alternative Backbones:**
- XceptionNet: Better inductive bias for convolutions
- ResNet-50: Simpler, faster training
- Vision Transformer (ViT): Latest SOTA (slower)

### 3. LSTM Temporal Modeling

```
Input: (batch_size, num_frames=30, feature_dim=1792)
    ↓
[LSTM Cell 1 - Forward Pass]
[LSTM Cell 1 - Backward Pass]  } Layer 1
    ↓
[Dropout: 30%]
    ↓
[LSTM Cell 2 - Forward Pass]
[LSTM Cell 2 - Backward Pass]  } Layer 2
    ↓
Output: (batch_size, num_frames=30, hidden×2=512)
```

**LSTM Configuration:**
```
hidden_size: 256
num_layers: 2
dropout: 0.3
bidirectional: True  (256 → 512 features)
```

**Why LSTM?**
- Sequential dependency modeling
- Vanishing gradient problem solved
- Long-range temporal patterns
- Bidirectional context (past + future)

**Temporal Receptive Field:**
- 30 frames @ 25 FPS = 1.2 seconds
- LSTM captures 1.2s of temporal context
- Sufficient for detecting frame-level artifacts

### 4. Attention Mechanism (Optional)

```
LSTM Output: (batch, 30, 512)
    ↓
[Linear Layer: 512 → 1]
    ↓
[Softmax along time dimension]
    ↓
Attention Weights: (batch, 30, 1)
    ↓
[Weighted Sum]: Σ(LSTM_output × weights)
    ↓
Attended Output: (batch, 512)
```

**Benefits:**
- Learns which frames contain manipulation artifacts
- Interpretable: Visualize important frames
- Improves robustness to irrelevant frames
- Reduces impact of low-quality frames

### 5. Classification Head

```
Input: (batch, 512)  # Attended LSTM output
    ↓
[Linear: 512 → 512]
[BatchNorm]
[ReLU]
[Dropout: 0.3]
    ↓
[Linear: 512 → 256]
[BatchNorm]
[ReLU]
[Dropout: 0.3]
    ↓
[Linear: 256 → 2]  # [Real, Fake] logits
    ↓
Output: (batch, 2)
```

---

## 📈 Model Specifications

### Parameter Count

```
Component              Parameters      Trainable
─────────────────────────────────────────────────
EfficientNet-B4        18.6M          Frozen/Fine-tune
LSTM (2×2)             5.2M           ✓ Trainable
FC Layers              1.3M           ✓ Trainable
─────────────────────────────────────────────────
Total                  25.1M          ~6.5M trainable
```

### Computational Complexity

| Component | MACs | Memory |
|-----------|------|--------|
| **CNN (30 frames)** | 234M | 850MB |
| **LSTM (30 steps)** | 45M | 120MB |
| **FC Layers** | 2.5M | 10MB |
| **Total** | 282M | ~1GB |

### Inference Time

```
GPU (NVIDIA RTX 3090):
├─ Preprocessing: ~2 seconds
├─ CNN Forward Pass: ~0.8 seconds
├─ LSTM Forward Pass: ~0.5 seconds
├─ Classification: ~0.1 seconds
└─ Total: ~3.4 seconds

CPU (Intel i7-12700K):
├─ Preprocessing: ~2 seconds
├─ CNN Forward Pass: ~8 seconds
├─ LSTM Forward Pass: ~3 seconds
├─ Classification: ~0.5 seconds
└─ Total: ~13.5 seconds
```

---

## 🎯 Loss Functions & Training

### Loss Function Strategy

```
Primary Loss: Focal Loss
    └─ Addresses class imbalance
    └─ Focuses on hard negatives
    └─ Formula: FL(p_t) = -α(1-p_t)^γ log(p_t)
    └─ Parameters: α=0.25, γ=2.0

Secondary: Weighted Binary Cross-Entropy
    └─ Weights adjust for dataset imbalance
    └─ weights = [0.4, 0.6] for [Real, Fake]
```

### Optimization Strategy

```
Optimizer: AdamW
├─ Learning Rate: 1e-4
├─ Betas: (0.9, 0.999)
├─ Weight Decay: 1e-5
└─ Gradient Clipping: 1.0

LR Scheduler: Cosine Annealing
├─ Warmup: 5 epochs (linear)
├─ Decay: Cosine to min_lr (1e-6)
├─ Cycles: 1 (no restarts)

Batch Size: 32 (training)
Gradient Accumulation: 1 step
Mixed Precision: FP16
```

---

## 🔍 Explainability Layer

### Grad-CAM Visualization

```
Input Image: (1, 224, 224, 3)
    ↓
[Forward Pass through CNN]
    ↓
[Backward Pass from target layer]
    ↓
[Compute gradients w.r.t. feature maps]
    ↓
[Weighted average of feature maps]
    ↓
[Upsample to input size]
    ↓
[Overlay on original image]
    ↓
Output: Heatmap showing important regions
```

**Target Layers:**
- `layer4` (final CNN block): Most relevant features
- `layer3`: Intermediate feature maps
- `layer2`: Low-level features

### Confidence Calibration

```
Raw Output (logits):     [0.8, 0.2]
    ↓
[Softmax]:               [0.73, 0.27]
    ↓
[Temperature Scaling]:   T=1.5 (calibrated)
    ↓
Calibrated Confidence:   [0.68, 0.32]
```

---

## 🏢 Deployment Architecture

### Streamlit App

```
User Browser
    ↓
[Streamlit Frontend]
├─ File upload (video/image)
├─ Preview display
└─ Results visualization
    ↓
[Streamlit Backend]
├─ File handling
├─ Preprocessing
└─ Model inference
    ↓
[Model Server]
└─ GPU acceleration (optional)
```

### FastAPI REST API

```
HTTP Request: POST /predict
    ↓
[Request Handler]
├─ Validate input
├─ Load file to memory
└─ Queue for processing
    ↓
[Worker Pool]
├─ Preprocessing
├─ Inference
└─ Postprocessing
    ↓
HTTP Response: JSON
{
  "label": "fake",
  "confidence": 0.94,
  "processing_time": 3.2,
  "heatmap_url": "..."
}
```

### Docker Containerization

```
docker build -t deepfake-detector:1.0 .
    ↓
Container Image
├─ Base: python:3.10-slim
├─ System deps: ffmpeg, opencv-libs
├─ Python packages: torch, streamlit, etc.
└─ Model weights: 500MB checkpoint
    ↓
docker run -p 8501:8501 deepfake-detector:1.0
    ↓
Application Server
├─ Streamlit UI: :8501
├─ FastAPI API: :8000 (optional)
└─ TensorBoard: :6006 (optional)
```

---

## 📊 Data Flow

### Training Pipeline

```
Raw Videos (MP4)
    ↓
[Data Loader]
├─ Load video frames
├─ Face detection
└─ Preprocessing
    ↓
[Augmentation]
├─ Color transforms
├─ Geometric transforms
└─ Noise injection
    ↓
[Model Training]
├─ Forward pass
├─ Loss computation
├─ Backward pass
└─ Weight update
    ↓
[Validation]
├─ Accuracy
├─ F1-score
├─ ROC-AUC
└─ Confusion matrix
    ↓
[Checkpointing]
└─ Save best model
```

### Inference Pipeline

```
Input Video (MP4, AVI, MOV)
    ↓
[Frame Extraction]
├─ 30 frames @ 25 FPS
├─ Confidence check: 0.95
└─ Face alignment
    ↓
[Preprocessing]
├─ Resize to 224×224
├─ Normalization
└─ Batching
    ↓
[Model Inference]
├─ CNN feature extraction
├─ LSTM temporal modeling
└─ Classification
    ↓
[Post-processing]
├─ Softmax probabilities
├─ Confidence scores
├─ Grad-CAM heatmap
└─ Formatting
    ↓
Output JSON
{
  "prediction": "fake",
  "confidence": 0.943,
  "probabilities": {"real": 0.057, "fake": 0.943},
  "processing_time": 3.4,
  "heatmap_base64": "...",
  "frames_processed": 30
}
```

---

## 🔐 Security & Robustness

### Adversarial Robustness

```
Techniques:
├─ Adversarial training
├─ Input perturbation testing
├─ Ensemble predictions
└─ Uncertainty quantification

Testing:
├─ FGSM attacks
├─ C&W attacks
└─ DeepFool attacks
```

### Input Validation

```
Video Input:
├─ Format check: MP4, AVI, MOV only
├─ Size check: < 500MB
├─ Duration check: 1-60 seconds
├─ Resolution check: >= 360p
└─ Frame rate check: >= 15 FPS

Image Input:
├─ Format check: JPG, PNG only
├─ Size check: < 10MB
├─ Resolution check: >= 224×224
└─ Face detection check: >= 1 face
```

---

## 🚀 Scaling Considerations

### Horizontal Scaling

```
Load Balancer (Nginx)
    ↓
┌─────────────────────────────────────┐
│  Instance 1 (Streamlit + Model)    │
│  Instance 2 (Streamlit + Model)    │
│  Instance 3 (FastAPI + Model)      │
│  Instance 4 (FastAPI + Model)      │
└─────────────────────────────────────┘
    ↓
    └─ Redis Queue for job distribution
```

### Vertical Scaling

```
Single Machine:
├─ GPU: NVIDIA A100 (80GB memory)
├─ CPU: AMD EPYC (64 cores)
├─ RAM: 256GB
└─ Storage: SSD RAID-10
```

---

## 📚 References

- **EfficientNet**: Tan & Le, 2019 - https://arxiv.org/abs/1905.11946
- **LSTM**: Hochreiter & Schmidhuber, 1997
- **Grad-CAM**: Selvaraju et al., 2016 - https://arxiv.org/abs/1610.02055
- **Focal Loss**: Lin et al., 2017 - https://arxiv.org/abs/1708.02002

---

*Last Updated: May 2026*
