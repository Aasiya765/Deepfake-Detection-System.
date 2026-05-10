"""
CNN+LSTM Model Architecture for Deepfake Detection

This module implements a hybrid CNN+LSTM model that combines spatial feature
extraction (CNN) with temporal modeling (LSTM) for detecting deepfakes.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models
from typing import Optional, Tuple, Dict, Any


class CNNLSTM(nn.Module):
    """
    Hybrid CNN+LSTM model for deepfake detection.
    
    Architecture:
        1. CNN Backbone: Extracts spatial features from individual frames
        2. LSTM Layers: Models temporal dependencies across frames
        3. Classification Head: Binary classification (Real/Fake)
    """
    
    def __init__(
        self,
        num_classes: int = 2,
        backbone: str = "efficientnet_b4",
        pretrained: bool = True,
        lstm_hidden_size: int = 256,
        lstm_num_layers: int = 2,
        lstm_dropout: float = 0.3,
        fc_dropout: float = 0.3,
        freeze_backbone: bool = False,
    ):
        """
        Initialize CNN+LSTM model.
        
        Args:
            num_classes: Number of output classes (2 for binary classification)
            backbone: CNN backbone architecture name
            pretrained: Whether to use pretrained weights
            lstm_hidden_size: Hidden size of LSTM layers
            lstm_num_layers: Number of LSTM layers
            lstm_dropout: Dropout rate for LSTM
            fc_dropout: Dropout rate for fully connected layers
            freeze_backbone: Whether to freeze CNN backbone weights
        """
        super().__init__()
        
        self.num_classes = num_classes
        self.backbone_name = backbone
        self.lstm_hidden_size = lstm_hidden_size
        self.lstm_num_layers = lstm_num_layers
        
        # Initialize CNN Backbone
        self.cnn_backbone = self._build_backbone(backbone, pretrained)
        
        # Freeze backbone if specified
        if freeze_backbone:
            for param in self.cnn_backbone.parameters():
                param.requires_grad = False
        
        # Get CNN output feature dimension
        cnn_out_features = self._get_cnn_out_features(backbone)
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=cnn_out_features,
            hidden_size=lstm_hidden_size,
            num_layers=lstm_num_layers,
            dropout=lstm_dropout,
            bidirectional=True,
            batch_first=True,
        )
        
        # Fully connected classification head
        lstm_output_size = lstm_hidden_size * 2  # Bidirectional
        
        self.fc_layers = nn.Sequential(
            nn.Linear(lstm_output_size, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(inplace=True),
            nn.Dropout(fc_dropout),
            
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(inplace=True),
            nn.Dropout(fc_dropout),
            
            nn.Linear(256, num_classes),
        )
        
        # Attention pooling
        self.attention = nn.Sequential(
            nn.Linear(lstm_output_size, 1),
            nn.Softmax(dim=1),
        )
    
    def _build_backbone(self, backbone: str, pretrained: bool) -> nn.Module:
        """Build CNN backbone."""
        if backbone.startswith("efficientnet"):
            model = models.get_model(backbone, pretrained=pretrained)
            # Remove classification head
            model.classifier = nn.Identity()
        elif backbone == "xception":
            # Assumes xception_pytorch or similar
            try:
                from torchvision.models import ResNet
                model = models.resnet50(pretrained=pretrained)
                model.fc = nn.Identity()
            except ImportError:
                raise ValueError(f"Backbone {backbone} not available")
        elif backbone.startswith("resnet"):
            model = models.resnet50(pretrained=pretrained) if backbone == "resnet50" else None
            if model is None:
                raise ValueError(f"Backbone {backbone} not supported")
            model.fc = nn.Identity()
        else:
            raise ValueError(f"Unknown backbone: {backbone}")
        
        return model
    
    def _get_cnn_out_features(self, backbone: str) -> int:
        """Get CNN output feature dimension."""
        feature_dims = {
            "efficientnet_b0": 1280,
            "efficientnet_b1": 1280,
            "efficientnet_b2": 1408,
            "efficientnet_b3": 1536,
            "efficientnet_b4": 1792,
            "efficientnet_b5": 2048,
            "efficientnet_b6": 2304,
            "efficientnet_b7": 2560,
            "resnet50": 2048,
            "xception": 2048,
        }
        
        if backbone in feature_dims:
            return feature_dims[backbone]
        else:
            raise ValueError(f"Unknown backbone output features: {backbone}")
    
    def forward(
        self,
        x: torch.Tensor,
        return_attention: bool = False,
    ) -> torch.Tensor | Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass through the model.
        
        Args:
            x: Input tensor of shape (batch_size, num_frames, channels, height, width)
            return_attention: Whether to return attention weights
            
        Returns:
            Logits of shape (batch_size, num_classes)
            If return_attention: (logits, attention_weights)
        """
        batch_size, num_frames, channels, height, width = x.shape
        
        # Reshape to process all frames together
        x = x.view(batch_size * num_frames, channels, height, width)
        
        # CNN feature extraction
        features = self.cnn_backbone(x)  # (batch_size * num_frames, feature_dim)
        
        # Reshape back to (batch_size, num_frames, feature_dim)
        feature_dim = features.shape[-1]
        features = features.view(batch_size, num_frames, feature_dim)
        
        # LSTM temporal modeling
        lstm_out, (h_n, c_n) = self.lstm(features)  # lstm_out: (batch, frames, hidden*2)
        
        # Attention-weighted pooling
        attention_weights = self.attention(lstm_out)  # (batch, frames, 1)
        attended_features = (lstm_out * attention_weights).sum(dim=1)  # (batch, hidden*2)
        
        # Classification
        logits = self.fc_layers(attended_features)  # (batch, num_classes)
        
        if return_attention:
            return logits, attention_weights.squeeze(-1)
        else:
            return logits


class SimpleConvLSTM(nn.Module):
    """
    Simplified CNN+LSTM model for faster training/inference.
    Uses a smaller backbone for reduced memory footprint.
    """
    
    def __init__(
        self,
        num_classes: int = 2,
        lstm_hidden_size: int = 128,
        lstm_num_layers: int = 1,
    ):
        """Initialize simplified model."""
        super().__init__()
        
        # Simple CNN backbone
        self.cnn = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=3, stride=2, padding=1),
            
            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        
        # LSTM
        self.lstm = nn.LSTM(
            input_size=128,
            hidden_size=lstm_hidden_size,
            num_layers=lstm_num_layers,
            dropout=0.2,
            bidirectional=True,
            batch_first=True,
        )
        
        # Classification head
        lstm_output_size = lstm_hidden_size * 2
        self.fc = nn.Sequential(
            nn.Linear(lstm_output_size, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes),
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass.
        
        Args:
            x: Input tensor (batch_size, num_frames, 3, 224, 224)
            
        Returns:
            Logits (batch_size, num_classes)
        """
        batch_size, num_frames, c, h, w = x.shape
        
        # Process frames through CNN
        x = x.view(batch_size * num_frames, c, h, w)
        features = self.cnn(x)
        features = features.view(batch_size * num_frames, -1)
        features = features.view(batch_size, num_frames, -1)
        
        # LSTM temporal modeling
        lstm_out, (h_n, c_n) = self.lstm(features)
        
        # Use last hidden state
        h_final = h_n[-1]  # (batch, lstm_hidden*2)
        
        # Classification
        logits = self.fc(h_final)
        
        return logits


class DeepfakeDetector(nn.Module):
    """
    Complete deepfake detector module with preprocessing and post-processing.
    """
    
    def __init__(
        self,
        model: nn.Module,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
    ):
        """
        Initialize detector.
        
        Args:
            model: Base model (CNN+LSTM)
            device: Device to run model on
        """
        super().__init__()
        self.model = model.to(device)
        self.device = device
    
    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Forward pass with post-processing.
        
        Args:
            x: Input tensor (batch, frames, 3, 224, 224)
            
        Returns:
            Dictionary with predictions and confidence scores
        """
        logits = self.model(x)
        
        # Softmax to get probabilities
        probs = F.softmax(logits, dim=1)
        
        # Get predictions
        predictions = torch.argmax(probs, dim=1)
        
        # Get confidence scores
        confidence, _ = torch.max(probs, dim=1)
        
        return {
            "logits": logits,
            "probabilities": probs,
            "predictions": predictions,
            "confidence": confidence,
        }


if __name__ == "__main__":
    # Test model
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    # Initialize model
    model = CNNLSTM(
        num_classes=2,
        backbone="efficientnet_b4",
        pretrained=True,
        lstm_hidden_size=256,
        lstm_num_layers=2,
    ).to(device)
    
    # Create dummy input (batch_size=2, num_frames=30, channels=3, height=224, width=224)
    dummy_input = torch.randn(2, 30, 3, 224, 224).to(device)
    
    # Forward pass
    output, attention = model(dummy_input, return_attention=True)
    
    print(f"Input shape: {dummy_input.shape}")
    print(f"Output shape: {output.shape}")
    print(f"Attention shape: {attention.shape}")
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
