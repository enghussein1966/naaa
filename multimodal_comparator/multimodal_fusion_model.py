#!/usr/bin/env python3
"""
Multimodal Fusion Model for Brain Analysis
==========================================

Combines multiple data modalities (EEG, MRI, Audio, Video, Text) for comprehensive brain analysis.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from transformers import AutoModel
from typing import Dict, List, Optional, Tuple
import numpy as np

class EEGEncoder(nn.Module):
    """Encoder for EEG signals"""
    
    def __init__(self, input_channels: int = 64, hidden_dim: int = 256):
        super().__init__()
        
        self.conv1 = nn.Conv1d(input_channels, 128, kernel_size=7, padding=3)
        self.conv2 = nn.Conv1d(128, 256, kernel_size=5, padding=2)
        self.conv3 = nn.Conv1d(256, hidden_dim, kernel_size=3, padding=1)
        
        self.bn1 = nn.BatchNorm1d(128)
        self.bn2 = nn.BatchNorm1d(256)
        self.bn3 = nn.BatchNorm1d(hidden_dim)
        
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch_size, channels, time_steps)
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        
        x = self.pool(x)  # (batch_size, hidden_dim, 1)
        x = x.squeeze(-1)  # (batch_size, hidden_dim)
        x = self.dropout(x)
        
        return x

class MRIImageEncoder(nn.Module):
    """Encoder for MRI images"""
    
    def __init__(self, input_channels: int = 1, hidden_dim: int = 256):
        super().__init__()
        
        # CNN layers
        self.conv1 = nn.Conv2d(input_channels, 64, kernel_size=7, stride=2, padding=3)
        self.conv2 = nn.Conv2d(64, 128, kernel_size=5, stride=2, padding=2)
        self.conv3 = nn.Conv2d(128, 256, kernel_size=3, stride=2, padding=1)
        self.conv4 = nn.Conv2d(256, hidden_dim, kernel_size=3, stride=2, padding=1)
        
        self.bn1 = nn.BatchNorm2d(64)
        self.bn2 = nn.BatchNorm2d(128)
        self.bn3 = nn.BatchNorm2d(256)
        self.bn4 = nn.BatchNorm2d(hidden_dim)
        
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch_size, channels, height, width)
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        x = F.relu(self.bn4(self.conv4(x)))
        
        x = self.pool(x)  # (batch_size, hidden_dim, 1, 1)
        x = x.squeeze(-1).squeeze(-1)  # (batch_size, hidden_dim)
        x = self.dropout(x)
        
        return x

class AudioEncoder(nn.Module):
    """Encoder for audio features"""
    
    def __init__(self, input_dim: int = 141, hidden_dim: int = 256):
        super().__init__()
        
        self.fc1 = nn.Linear(input_dim, 512)
        self.fc2 = nn.Linear(512, 256)
        self.fc3 = nn.Linear(256, hidden_dim)
        
        self.bn1 = nn.BatchNorm1d(512)
        self.bn2 = nn.BatchNorm1d(256)
        self.bn3 = nn.BatchNorm1d(hidden_dim)
        
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch_size, features, time_steps)
        x = x.mean(dim=2)  # Average over time: (batch_size, features)
        
        x = F.relu(self.bn1(self.fc1(x)))
        x = F.relu(self.bn2(self.fc2(x)))
        x = F.relu(self.bn3(self.fc3(x)))
        x = self.dropout(x)
        
        return x

class VideoEncoder(nn.Module):
    """Encoder for video sequences"""
    
    def __init__(self, input_channels: int = 1, hidden_dim: int = 256):
        super().__init__()
        
        # 3D CNN for video
        self.conv3d_1 = nn.Conv3d(input_channels, 32, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.conv3d_2 = nn.Conv3d(32, 64, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.conv3d_3 = nn.Conv3d(64, 128, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        
        self.bn3d_1 = nn.BatchNorm3d(32)
        self.bn3d_2 = nn.BatchNorm3d(64)
        self.bn3d_3 = nn.BatchNorm3d(128)
        
        self.pool3d = nn.AdaptiveAvgPool3d(1)
        self.fc = nn.Linear(128, hidden_dim)
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch_size, frames, channels, height, width)
        x = x.unsqueeze(1)  # Add channel dimension: (batch_size, 1, frames, height, width)
        
        x = F.relu(self.bn3d_1(self.conv3d_1(x)))
        x = F.relu(self.bn3d_2(self.conv3d_2(x)))
        x = F.relu(self.bn3d_3(self.conv3d_3(x)))
        
        x = self.pool3d(x)  # (batch_size, 128, 1, 1, 1)
        x = x.squeeze(-1).squeeze(-1).squeeze(-1)  # (batch_size, 128)
        x = self.fc(x)  # (batch_size, hidden_dim)
        x = self.dropout(x)
        
        return x

class TextEncoder(nn.Module):
    """Encoder for text data using BERT"""
    
    def __init__(self, hidden_dim: int = 256):
        super().__init__()
        
        self.bert = AutoModel.from_pretrained('bert-base-uncased')
        self.fc = nn.Linear(768, hidden_dim)  # BERT output is 768
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch_size, seq_length)
        outputs = self.bert(input_ids=x)
        pooled_output = outputs.pooler_output  # (batch_size, 768)
        
        x = self.fc(pooled_output)  # (batch_size, hidden_dim)
        x = self.dropout(x)
        
        return x

class AttentionFusion(nn.Module):
    """Attention-based fusion of multiple modalities"""
    
    def __init__(self, hidden_dim: int = 256, num_modalities: int = 5):
        super().__init__()
        
        self.hidden_dim = hidden_dim
        self.num_modalities = num_modalities
        
        # Attention weights for each modality
        self.attention_weights = nn.Parameter(torch.randn(num_modalities, hidden_dim))
        
        # Fusion layers
        self.fusion_fc1 = nn.Linear(hidden_dim * num_modalities, hidden_dim * 2)
        self.fusion_fc2 = nn.Linear(hidden_dim * 2, hidden_dim)
        
        self.dropout = nn.Dropout(0.3)
    
    def forward(self, modalities: Dict[str, torch.Tensor]) -> torch.Tensor:
        # modalities: dict with keys 'eeg', 'mri', 'audio', 'video', 'text'
        # Each value: (batch_size, hidden_dim)
        
        # Stack all modalities
        stacked = torch.stack(list(modalities.values()), dim=1)  # (batch_size, num_modalities, hidden_dim)
        
        # Calculate attention weights
        attention_scores = torch.matmul(stacked, self.attention_weights.T)  # (batch_size, num_modalities, num_modalities)
        attention_weights = F.softmax(attention_scores, dim=1)
        
        # Apply attention
        attended = torch.matmul(attention_weights, stacked)  # (batch_size, num_modalities, hidden_dim)
        
        # Flatten and fuse
        fused = attended.view(attended.size(0), -1)  # (batch_size, num_modalities * hidden_dim)
        
        # Final fusion layers
        fused = F.relu(self.fusion_fc1(fused))
        fused = F.relu(self.fusion_fc2(fused))
        fused = self.dropout(fused)
        
        return fused

class MultimodalBrainModel(nn.Module):
    """Complete multimodal brain analysis model"""
    
    def __init__(self, 
                 hidden_dim: int = 256,
                 num_classes: int = 10,
                 modalities: List[str] = None):
        super().__init__()
        
        if modalities is None:
            modalities = ['eeg', 'mri', 'audio', 'video', 'text']
        
        self.modalities = modalities
        self.hidden_dim = hidden_dim
        
        # Initialize encoders for each modality
        self.encoders = nn.ModuleDict()
        
        if 'eeg' in modalities:
            self.encoders['eeg'] = EEGEncoder(hidden_dim=hidden_dim)
        
        if 'mri' in modalities:
            self.encoders['mri'] = MRIImageEncoder(hidden_dim=hidden_dim)
        
        if 'audio' in modalities:
            self.encoders['audio'] = AudioEncoder(hidden_dim=hidden_dim)
        
        if 'video' in modalities:
            self.encoders['video'] = VideoEncoder(hidden_dim=hidden_dim)
        
        if 'text' in modalities:
            self.encoders['text'] = TextEncoder(hidden_dim=hidden_dim)
        
        # Fusion module
        self.fusion = AttentionFusion(hidden_dim=hidden_dim, num_modalities=len(modalities))
        
        # Classification head
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim // 2, num_classes)
        )
        
        # Regression head for continuous predictions
        self.regressor = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim // 2, 1)
        )
    
    def forward(self, batch: Dict[str, torch.Tensor]) -> Dict[str, torch.Tensor]:
        """
        Forward pass through the multimodal model
        
        Args:
            batch: Dictionary containing data for each modality
                - 'eeg': (batch_size, channels, time_steps)
                - 'mri': (batch_size, channels, height, width)
                - 'audio': (batch_size, features, time_steps)
                - 'video': (batch_size, frames, height, width)
                - 'text': (batch_size, seq_length)
        
        Returns:
            Dictionary containing predictions
        """
        # Encode each modality
        encoded_modalities = {}
        
        for modality in self.modalities:
            if modality in batch and modality in self.encoders:
                encoded_modalities[modality] = self.encoders[modality](batch[modality])
        
        # Fuse modalities
        fused_features = self.fusion(encoded_modalities)
        
        # Classification
        class_logits = self.classifier(fused_features)
        class_probs = F.softmax(class_logits, dim=1)
        
        # Regression (e.g., for severity scores)
        regression_output = self.regressor(fused_features)
        
        return {
            'class_logits': class_logits,
            'class_probs': class_probs,
            'regression_output': regression_output,
            'fused_features': fused_features,
            'attention_weights': encoded_modalities
        }
    
    def get_modality_importance(self, batch: Dict[str, torch.Tensor]) -> Dict[str, float]:
        """Get importance scores for each modality"""
        with torch.no_grad():
            encoded_modalities = {}
            
            for modality in self.modalities:
                if modality in batch and modality in self.encoders:
                    encoded_modalities[modality] = self.encoders[modality](batch[modality])
            
            # Calculate attention weights
            stacked = torch.stack(list(encoded_modalities.values()), dim=1)
            attention_scores = torch.matmul(stacked, self.fusion.attention_weights.T)
            attention_weights = F.softmax(attention_scores, dim=1)
            
            # Average attention weights across batch
            avg_attention = attention_weights.mean(dim=0).diagonal()
            
            importance = {}
            for i, modality in enumerate(self.modalities):
                importance[modality] = avg_attention[i].item()
            
            return importance

def create_multimodal_model(config: Dict) -> MultimodalBrainModel:
    """Create multimodal model from configuration"""
    
    return MultimodalBrainModel(
        hidden_dim=config.get('hidden_dim', 256),
        num_classes=config.get('num_classes', 10),
        modalities=config.get('modalities', ['eeg', 'mri', 'audio', 'video', 'text'])
    )

# Example usage
if __name__ == "__main__":
    # Model configuration
    config = {
        'hidden_dim': 256,
        'num_classes': 5,  # e.g., ['normal', 'alzheimer', 'parkinson', 'epilepsy', 'tumor']
        'modalities': ['eeg', 'mri', 'text']
    }
    
    # Create model
    model = create_multimodal_model(config)
    
    # Example batch
    batch_size = 4
    batch = {
        'eeg': torch.randn(batch_size, 64, 1000),
        'mri': torch.randn(batch_size, 1, 224, 224),
        'text': torch.randint(0, 1000, (batch_size, 512))
    }
    
    # Forward pass
    outputs = model(batch)
    
    print(f"Class logits shape: {outputs['class_logits'].shape}")
    print(f"Class probabilities shape: {outputs['class_probs'].shape}")
    print(f"Regression output shape: {outputs['regression_output'].shape}")
    
    # Get modality importance
    importance = model.get_modality_importance(batch)
    print(f"Modality importance: {importance}") 