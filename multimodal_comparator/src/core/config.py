"""
Core application configuration and settings
"""

import os
from pathlib import Path
from typing import Optional, List, Dict, Any
try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

class Settings(BaseSettings):
    """Application settings and configuration"""
    
    # Application Info
    app_name: str = "Multimodal Comparator"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: Optional[str] = None
    
    # API Settings
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_workers: int = 1
    
    # File Storage
    upload_dir: str = "data/uploads"
    temp_dir: str = "data/temp"
    reports_dir_path: str = "data/reports"
    cache_dir_path: str = "data/cache"
    
    # Processing Settings
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    supported_image_formats: list = [".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"]
    supported_video_formats: list = [".mp4", ".avi", ".mov", ".mkv", ".webm"]
    supported_audio_formats: list = [".mp3", ".wav", ".flac", ".aac", ".ogg"]
    supported_text_formats: list = [".txt", ".md", ".rtf", ".doc", ".docx"]
    
    # Model Settings
    sentence_transformer_model: str = "all-MiniLM-L6-v2"
    clip_model: str = "ViT-B/32"
    efficientnet_model: str = "efficientnet-b0"
    
    # Processing Limits
    max_concurrent_jobs: int = 3
    job_timeout: int = 300  # 5 minutes
    
    # Cache Settings
    enable_embedding_cache: bool = True
    cache_ttl: int = 86400  # 24 hours
    
    @property
    def base_dir(self):
        """Get the base application directory"""
        return Path(__file__).parent.parent.parent
    
    @property
    def data_dir(self):
        """Get the data directory"""
        data_dir = self.base_dir / "data"
        data_dir.mkdir(exist_ok=True, parents=True)
        return data_dir
    
    @property
    def uploads_dir(self):
        """Get the uploads directory"""
        uploads_dir = self.data_dir / "uploads"
        uploads_dir.mkdir(exist_ok=True, parents=True)
        return uploads_dir
    
    @property
    def reports_dir(self):
        """Get the reports directory"""
        reports_dir = self.base_dir / self.reports_dir_path
        reports_dir.mkdir(exist_ok=True, parents=True)
        return reports_dir
    
    @property
    def cache_dir(self):
        """Get the cache directory"""
        cache_dir = self.base_dir / self.cache_dir_path
        cache_dir.mkdir(exist_ok=True, parents=True)
        return cache_dir
    
    def get_file_type(self, filename: str):
        """Determine file type based on extension"""
        ext = Path(filename).suffix.lower()
        if ext in self.supported_image_formats:
            return "image"
        elif ext in self.supported_video_formats:
            return "video"
        elif ext in self.supported_audio_formats:
            return "audio"
        elif ext in self.supported_text_formats:
            return "text"
        return None
    
    def is_allowed_file(self, filename: str) -> bool:
        """Check if a file is allowed based on its extension"""
        return self.get_file_type(filename) is not None
    
    class Config:
        env_file = ".env"
        env_prefix = "MC_"

# Global settings instance
settings = Settings()

def get_settings() -> Settings:
    """Get the application settings"""
    return settings

# Algorithm configurations
ALGORITHM_CONFIGS = {
    "image": {
        "phash": {
            "name": "Perceptual Hash",
            "description": "Fast structural similarity using perceptual hashing",
            "fast": True
        },
        "ssim": {
            "name": "Structural Similarity (SSIM)",
            "description": "Structural similarity index measure",
            "fast": True
        },
        "histogram": {
            "name": "Color Histograms",
            "description": "Color distribution analysis",
            "fast": True
        },
        "clip": {
            "name": "CLIP Embeddings",
            "description": "Deep learning semantic similarity using OpenAI CLIP",
            "fast": False
        },
        "efficientnet": {
            "name": "EfficientNet Features",
            "description": "CNN-based feature comparison using EfficientNet",
            "fast": False
        }
    },
    "text": {
        "levenshtein": {
            "name": "Levenshtein Distance",
            "description": "Character-level edit distance",
            "fast": True
        },
        "jaccard": {
            "name": "Jaccard Similarity",
            "description": "Word overlap analysis",
            "fast": True
        },
        "tfidf": {
            "name": "TF-IDF Vectors",
            "description": "Term frequency-inverse document frequency analysis",
            "fast": True
        },
        "sentence_transformer": {
            "name": "Sentence Transformers",
            "description": "Semantic similarity using BERT-based models",
            "fast": False
        }
    },
    "audio": {
        "mfcc": {
            "name": "MFCC Features",
            "description": "Mel-frequency cepstral coefficients analysis",
            "fast": False
        },
        "chroma": {
            "name": "Chroma Features",
            "description": "Harmonic content analysis",
            "fast": True
        },
        "spectral": {
            "name": "Spectral Analysis",
            "description": "Frequency domain comparison",
            "fast": True
        },
        "dtw": {
            "name": "Dynamic Time Warping",
            "description": "Temporal alignment comparison",
            "fast": False
        }
    },
    "video": {
        "keyframes": {
            "name": "Keyframe Extraction",
            "description": "Representative frame analysis",
            "fast": False
        },
        "temporal": {
            "name": "Temporal Alignment",
            "description": "Duration and timing comparison",
            "fast": True
        }
    }
}

def get_algorithm_config(media_type: str, algorithm: str):
    """Get configuration for a specific algorithm"""
    return ALGORITHM_CONFIGS.get(media_type, {}).get(algorithm)

def get_available_algorithms(media_type: str):
    """Get list of available algorithms for a media type"""
    return list(ALGORITHM_CONFIGS.get(media_type, {}).keys())

def get_fast_algorithms(media_type: str):
    """Get list of fast algorithms for a media type"""
    algorithms = ALGORITHM_CONFIGS.get(media_type, {})
    return [name for name, config in algorithms.items() if config.get("fast", False)]