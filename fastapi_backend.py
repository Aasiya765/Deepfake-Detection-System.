"""
FastAPI Backend for Deepfake Detection
REST API endpoints for React frontend integration
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import torch
import torch.nn.functional as F
import cv2
import numpy as np
import uuid
import os
from pathlib import Path
from typing import Optional, Dict, List
import aiofiles
from datetime import datetime
import json
from pydantic import BaseModel
import logging
from sqlalchemy import create_engine, Column, String, Float, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# ============================================================================
# CONFIGURATION
# ============================================================================

API_HOST = "0.0.0.0"
API_PORT = 8000
UPLOAD_DIR = Path("uploads")
RESULTS_DIR = Path("results")
LOG_DIR = Path("logs")

# Create directories
UPLOAD_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / "api.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = "sqlite:///./deepfake_detection.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ============================================================================
# DATABASE MODELS
# ============================================================================

class AnalysisRecord(Base):
    """Database model for storing analysis results"""
    __tablename__ = "analyses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String, index=True)
    file_type = Column(String)  # "image" or "video"
    file_size = Column(Integer)
    prediction = Column(String)  # "real" or "fake"
    confidence_real = Column(Float)
    confidence_fake = Column(Float)
    processing_time = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    ip_address = Column(String)
    
    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "prediction": self.prediction,
            "confidence_real": self.confidence_real,
            "confidence_fake": self.confidence_fake,
            "processing_time": self.processing_time,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

Base.metadata.create_all(bind=engine)

# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class PredictionResponse(BaseModel):
    """Response model for predictions"""
    success: bool
    prediction: str
    confidence: float
    confidence_real: float
    confidence_fake: float
    processing_time: float
    analysis_id: str
    message: str = ""

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    device: str
    model_loaded: bool
    gpu_available: bool

class AnalysisHistoryItem(BaseModel):
    """Analysis history item"""
    id: str
    filename: str
    file_type: str
    prediction: str
    confidence: float
    timestamp: str

# ============================================================================
# FASTAPI APP SETUP
# ============================================================================

app = FastAPI(
    title="Deepfake Detection API",
    description="API for detecting deepfakes using CNN+LSTM",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# MODEL LOADING
# ============================================================================

class ModelManager:
    """Manages model loading and inference"""
    
    def __init__(self):
        self.model = None
        self.device = None
        self.model_loaded = False
        self.load_model()
    
    def load_model(self):
        """Load pretrained model"""
        try:
            from src.models import CNNLSTM
            
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            
            self.model = CNNLSTM(
                num_classes=2,
                backbone="efficientnet_b4",
                pretrained=True,
                lstm_hidden_size=256,
                lstm_num_layers=2,
            ).to(self.device)
            
            # Load checkpoint
            checkpoint_path = "checkpoints/best_model.pth"
            if os.path.exists(checkpoint_path):
                checkpoint = torch.load(checkpoint_path, map_location=self.device)
                if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
                    self.model.load_state_dict(checkpoint["model_state_dict"])
                else:
                    self.model.load_state_dict(checkpoint)
            
            self.model.eval()
            self.model_loaded = True
            logger.info(f"Model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.model_loaded = False
    
    def predict(self, frames: torch.Tensor) -> Dict:
        """Run inference"""
        if not self.model_loaded:
            raise ValueError("Model not loaded")
        
        try:
            with torch.no_grad():
                frames = frames.to(self.device)
                logits = self.model(frames)
                probs = F.softmax(logits, dim=1)
                
                prediction = torch.argmax(probs, dim=1).item()
                
                return {
                    "prediction": "fake" if prediction == 1 else "real",
                    "confidence_real": probs[0, 0].item(),
                    "confidence_fake": probs[0, 1].item(),
                    "confidence": max(probs[0, 0].item(), probs[0, 1].item()),
                }
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            raise

# Initialize model manager
model_manager = ModelManager()

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def extract_frames(video_path: str, num_frames: int = 30) -> Optional[np.ndarray]:
    """Extract frames from video"""
    try:
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        frames = []
        frame_idx = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_idx in frame_indices:
                frame_resized = cv2.resize(frame, (224, 224))
                frames.append(frame_resized)
            
            frame_idx += 1
            if len(frames) == num_frames:
                break
        
        cap.release()
        
        while len(frames) < num_frames:
            frames.append(np.zeros((224, 224, 3), dtype=np.uint8))
        
        return np.stack(frames)
    except Exception as e:
        logger.error(f"Frame extraction error: {e}")
        return None

def preprocess_frames(frames: np.ndarray) -> torch.Tensor:
    """Preprocess frames"""
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    
    frames_normalized = []
    for frame in frames:
        frame = frame.astype(np.float32) / 255.0
        frame = (frame - mean) / std
        frames_normalized.append(frame)
    
    frames_tensor = torch.from_numpy(np.stack(frames_normalized))
    frames_tensor = frames_tensor.permute(0, 3, 1, 2).unsqueeze(0)
    
    return frames_tensor

def process_image(image_path: str) -> Dict:
    """Process single image"""
    try:
        img = cv2.imread(image_path)
        img_resized = cv2.resize(img, (224, 224))
        
        mean = np.array([0.485, 0.456, 0.406])
        std = np.array([0.229, 0.224, 0.225])
        
        img_normalized = img_resized.astype(np.float32) / 255.0
        img_normalized = (img_normalized - mean) / std
        
        img_tensor = torch.from_numpy(img_normalized).permute(2, 0, 1).unsqueeze(0).unsqueeze(0)
        
        return model_manager.predict(img_tensor)
    except Exception as e:
        logger.error(f"Image processing error: {e}")
        raise

def save_analysis_record(
    filename: str,
    file_type: str,
    file_size: int,
    prediction: str,
    confidence_real: float,
    confidence_fake: float,
    processing_time: float,
    ip_address: str
) -> str:
    """Save analysis to database"""
    try:
        db = SessionLocal()
        record = AnalysisRecord(
            filename=filename,
            file_type=file_type,
            file_size=file_size,
            prediction=prediction,
            confidence_real=confidence_real,
            confidence_fake=confidence_fake,
            processing_time=processing_time,
            ip_address=ip_address,
        )
        db.add(record)
        db.commit()
        record_id = record.id
        db.close()
        return record_id
    except Exception as e:
        logger.error(f"Database error: {e}")
        return str(uuid.uuid4())

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "device": str(model_manager.device),
        "model_loaded": model_manager.model_loaded,
        "gpu_available": torch.cuda.is_available(),
    }

@app.post("/predict/video", response_model=PredictionResponse)
async def predict_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    """Predict on video file"""
    start_time = datetime.now()
    analysis_id = str(uuid.uuid4())
    
    try:
        # Validate file
        if file.content_type not in ["video/mp4", "video/x-msvideo", "video/quicktime", "video/x-matroska"]:
            raise HTTPException(status_code=400, detail="Invalid video format")
        
        if file.size > 500 * 1024 * 1024:  # 500MB limit
            raise HTTPException(status_code=400, detail="File too large (max 500MB)")
        
        # Save file
        file_path = UPLOAD_DIR / f"{analysis_id}_{file.filename}"
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)
        
        # Extract frames
        frames = extract_frames(str(file_path))
        if frames is None:
            raise HTTPException(status_code=400, detail="Could not extract frames from video")
        
        # Preprocess
        frames_tensor = preprocess_frames(frames)
        
        # Predict
        result = model_manager.predict(frames_tensor)
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Save record
        record_id = save_analysis_record(
            filename=file.filename,
            file_type="video",
            file_size=file.size,
            prediction=result["prediction"],
            confidence_real=result["confidence_real"],
            confidence_fake=result["confidence_fake"],
            processing_time=processing_time,
            ip_address="127.0.0.1",  # Get from request in production
        )
        
        # Clean up file
        background_tasks.add_task(os.remove, str(file_path))
        
        logger.info(f"Video analysis {record_id}: {result['prediction']} ({result['confidence']:.2%})")
        
        return {
            "success": True,
            "prediction": result["prediction"],
            "confidence": result["confidence"],
            "confidence_real": result["confidence_real"],
            "confidence_fake": result["confidence_fake"],
            "processing_time": processing_time,
            "analysis_id": record_id,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in video prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/image", response_model=PredictionResponse)
async def predict_image(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    """Predict on image file"""
    start_time = datetime.now()
    analysis_id = str(uuid.uuid4())
    
    try:
        # Validate file
        if file.content_type not in ["image/jpeg", "image/png", "image/bmp"]:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        if file.size > 50 * 1024 * 1024:  # 50MB limit
            raise HTTPException(status_code=400, detail="File too large (max 50MB)")
        
        # Save file
        file_path = UPLOAD_DIR / f"{analysis_id}_{file.filename}"
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)
        
        # Process image
        result = process_image(str(file_path))
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Save record
        record_id = save_analysis_record(
            filename=file.filename,
            file_type="image",
            file_size=file.size,
            prediction=result["prediction"],
            confidence_real=result["confidence_real"],
            confidence_fake=result["confidence_fake"],
            processing_time=processing_time,
            ip_address="127.0.0.1",
        )
        
        # Clean up
        background_tasks.add_task(os.remove, str(file_path))
        
        logger.info(f"Image analysis {record_id}: {result['prediction']} ({result['confidence']:.2%})")
        
        return {
            "success": True,
            "prediction": result["prediction"],
            "confidence": result["confidence"],
            "confidence_real": result["confidence_real"],
            "confidence_fake": result["confidence_fake"],
            "processing_time": processing_time,
            "analysis_id": record_id,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in image prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    """Get analysis result by ID"""
    try:
        db = SessionLocal()
        record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
        db.close()
        
        if not record:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        return record.to_dict()
    except Exception as e:
        logger.error(f"Error retrieving analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def get_history(limit: int = 50, offset: int = 0):
    """Get analysis history"""
    try:
        db = SessionLocal()
        records = db.query(AnalysisRecord)\
            .order_by(AnalysisRecord.timestamp.desc())\
            .limit(limit)\
            .offset(offset)\
            .all()
        db.close()
        
        return {
            "total": len(records),
            "analyses": [r.to_dict() for r in records]
        }
    except Exception as e:
        logger.error(f"Error retrieving history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Get statistics"""
    try:
        db = SessionLocal()
        
        total = db.query(AnalysisRecord).count()
        real_count = db.query(AnalysisRecord).filter(AnalysisRecord.prediction == "real").count()
        fake_count = db.query(AnalysisRecord).filter(AnalysisRecord.prediction == "fake").count()
        
        avg_confidence_real = db.query(AnalysisRecord.confidence_real).filter(
            AnalysisRecord.prediction == "real"
        ).scalar()
        
        avg_confidence_fake = db.query(AnalysisRecord.confidence_fake).filter(
            AnalysisRecord.prediction == "fake"
        ).scalar()
        
        db.close()
        
        return {
            "total_analyses": total,
            "real_count": real_count,
            "fake_count": fake_count,
            "real_percentage": (real_count / total * 100) if total > 0 else 0,
            "fake_percentage": (fake_count / total * 100) if total > 0 else 0,
            "avg_confidence_real": float(avg_confidence_real) if avg_confidence_real else 0,
            "avg_confidence_fake": float(avg_confidence_fake) if avg_confidence_fake else 0,
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/batch")
async def batch_analysis(files: List[UploadFile] = File(...)):
    """Batch analysis of multiple files"""
    results = []
    
    for file in files:
        try:
            if file.content_type.startswith("video"):
                response = await predict_video(file)
            elif file.content_type.startswith("image"):
                response = await predict_image(file)
            else:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": "Unsupported file type"
                })
                continue
            
            results.append({
                "filename": file.filename,
                "success": response.success,
                "prediction": response.prediction,
                "confidence": response.confidence,
                "analysis_id": response.analysis_id,
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "success": False,
                "error": str(e)
            })
    
    return {"results": results}

# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """API root"""
    return {
        "name": "Deepfake Detection API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "predict_video": "/predict/video",
            "predict_image": "/predict/image",
            "get_analysis": "/analysis/{analysis_id}",
            "history": "/history",
            "stats": "/stats",
            "batch": "/batch",
            "docs": "/docs",
        }
    }

# ============================================================================
# STARTUP/SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """On startup"""
    logger.info("API started")
    logger.info(f"Model loaded: {model_manager.model_loaded}")
    logger.info(f"Device: {model_manager.device}")

@app.on_event("shutdown")
async def shutdown_event():
    """On shutdown"""
    logger.info("API shutdown")

# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        log_level="info",
    )
