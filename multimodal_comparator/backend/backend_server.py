"""
Standalone Backend API Server for Multimodal Comparator
"""

import sys
import os
from pathlib import Path
import uvicorn
import logging

# Add paths
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple FastAPI app for testing
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Any
import json
from datetime import datetime

app = FastAPI(
    title="Multimodal Comparator API",
    description="API for comparing images, audio, video, and text files",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for demo
media_items = []
comparisons = []

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Multimodal Comparator Backend API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "upload": "/api/media/upload",
            "compare": "/api/compare",
            "algorithms": "/api/algorithms"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "media_items": len(media_items),
        "comparisons": len(comparisons)
    }

@app.post("/api/media/upload")
async def upload_media(file: UploadFile = File(...)):
    """Upload a media file"""
    try:
        # Simple file validation
        allowed_types = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp', 
                        '.mp4', '.avi', '.mov', '.mkv', '.webm',
                        '.mp3', '.wav', '.flac', '.aac', '.ogg',
                        '.txt', '.md', '.rtf', '.doc', '.docx']
        
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in allowed_types:
            raise HTTPException(status_code=400, detail="File type not supported")
        
        # Determine file type
        if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']:
            file_type = "image"
        elif file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
            file_type = "video"
        elif file_ext in ['.mp3', '.wav', '.flac', '.aac', '.ogg']:
            file_type = "audio"
        elif file_ext in ['.txt', '.md', '.rtf', '.doc', '.docx']:
            file_type = "text"
        else:
            file_type = "unknown"
        
        # Create media item record
        media_item = {
            "id": len(media_items) + 1,
            "filename": file.filename,
            "file_type": file_type,
            "size": file.size,
            "uploaded_at": datetime.now().isoformat(),
            "status": "uploaded"
        }
        
        media_items.append(media_item)
        
        return {
            "id": media_item["id"],
            "filename": media_item["filename"],
            "file_type": media_item["file_type"],
            "size": media_item["size"],
            "message": "File uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/media")
async def list_media():
    """List uploaded media files"""
    return {
        "items": media_items,
        "total": len(media_items)
    }

@app.post("/api/compare")
async def compare_media(
    source_id: int,
    target_id: int,
    algorithm: str = "auto"
):
    """Compare two media items"""
    try:
        # Find media items
        source_item = next((item for item in media_items if item["id"] == source_id), None)
        target_item = next((item for item in media_items if item["id"] == target_id), None)
        
        if not source_item or not target_item:
            raise HTTPException(status_code=404, detail="Media item not found")
        
        if source_item["file_type"] != target_item["file_type"]:
            raise HTTPException(status_code=400, detail="Media types must match")
        
        # Mock comparison result
        import random
        similarity_score = random.uniform(0.3, 0.95)
        
        comparison = {
            "id": len(comparisons) + 1,
            "source_id": source_id,
            "target_id": target_id,
            "algorithm": algorithm,
            "file_type": source_item["file_type"],
            "similarity_score": similarity_score,
            "created_at": datetime.now().isoformat(),
            "status": "completed",
            "details": {
                "processing_time": f"{random.uniform(0.5, 3.0):.2f}s",
                "method": f"{algorithm} comparison for {source_item['file_type']} files"
            }
        }
        
        comparisons.append(comparison)
        
        return comparison
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Comparison error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/comparisons")
async def list_comparisons():
    """List comparison history"""
    return {
        "items": comparisons,
        "total": len(comparisons)
    }

@app.get("/api/algorithms")
async def get_algorithms():
    """Get available algorithms by media type"""
    return {
        "image": {
            "phash": {"name": "Perceptual Hash", "fast": True},
            "ssim": {"name": "Structural Similarity", "fast": True},
            "histogram": {"name": "Color Histograms", "fast": True},
            "clip": {"name": "CLIP Embeddings", "fast": False},
            "efficientnet": {"name": "EfficientNet Features", "fast": False}
        },
        "text": {
            "levenshtein": {"name": "Levenshtein Distance", "fast": True},
            "jaccard": {"name": "Jaccard Similarity", "fast": True},
            "tfidf": {"name": "TF-IDF Vectors", "fast": True},
            "sentence_transformer": {"name": "Sentence Transformers", "fast": False}
        },
        "audio": {
            "mfcc": {"name": "MFCC Features", "fast": False},
            "chroma": {"name": "Chroma Features", "fast": True},
            "spectral": {"name": "Spectral Analysis", "fast": True},
            "dtw": {"name": "Dynamic Time Warping", "fast": False}
        },
        "video": {
            "keyframes": {"name": "Keyframe Extraction", "fast": False},
            "temporal": {"name": "Temporal Alignment", "fast": True}
        }
    }

@app.get("/api/algorithms/{media_type}")
async def get_algorithms_for_type(media_type: str):
    """Get algorithms for specific media type"""
    algorithms = await get_algorithms()
    if media_type not in algorithms:
        raise HTTPException(status_code=404, detail="Media type not supported")
    return algorithms[media_type]

def main():
    """Run the API server"""
    print("🚀 Starting Multimodal Comparator Backend API...")
    print("📁 Working directory:", os.getcwd())
    print("🌐 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔄 Interactive API: http://localhost:8000/redoc")
    print("\\n✅ Server starting...")
    
    try:
        uvicorn.run(
            "backend_server:app",
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == "__main__":
    main()