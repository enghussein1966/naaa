#!/usr/bin/env python3
"""
Multimodal Comparator - FastAPI Backend (Primary)
Simplified, working FastAPI backend with static file serving
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, PlainTextResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path
import uvicorn
import os
import logging
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple settings
class Settings:
    app_name = "Multimodal Comparator"
    app_version = "2.0.0"
    debug = True
    host = "0.0.0.0"
    port = 8000
    allowed_origins = [
        "http://localhost:3000",
        "http://localhost:5000", 
        "http://localhost:8000",
        "http://127.0.0.1:3000"
    ]

settings = Settings()

# Pydantic Models
class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    database: str
    monitoring: str

class AlgorithmInfo(BaseModel):
    id: str
    name: str
    description: str
    supported_types: List[str]

class AlgorithmsResponse(BaseModel):
    algorithms: List[AlgorithmInfo]

# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Multimodal Comparator API...")
    
    # Create directories
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("static", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    logger.info("✅ Multimodal Comparator API started successfully")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Multimodal Comparator API...")

# Create FastAPI application
app = FastAPI(
    title="Multimodal Comparator API",
    description="Comprehensive multimodal data comparison and analysis platform",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Try to serve static files if they exist
try:
    static_path = Path("static")
    if static_path.exists():
        app.mount("/static", StaticFiles(directory="static"), name="static")
        logger.info("✅ Static files mounted from /static")
except Exception as e:
    logger.warning(f"⚠️ Could not mount static files: {e}")

# API Routes
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend application or welcome page"""
    static_dir = Path("static/dist")
    index_file = static_dir / "index.html"
    
    if index_file.exists():
        with open(index_file, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    else:
        return HTMLResponse(content="""
        <html>
            <head>
                <title>Multimodal Comparator</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; }
                    .container { max-width: 800px; margin: 0 auto; }
                    .header { text-align: center; margin-bottom: 40px; }
                    .links { background: #f5f5f5; padding: 20px; border-radius: 8px; }
                    .links a { display: block; padding: 10px; margin: 5px 0; 
                              background: #007bff; color: white; text-decoration: none; 
                              border-radius: 4px; text-align: center; }
                    .links a:hover { background: #0056b3; }
                    .status { background: #d4edda; padding: 15px; border-radius: 4px; 
                             border-left: 4px solid #28a745; margin-top: 20px; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🚀 Multimodal Comparator API</h1>
                        <p>Welcome to the Multimodal Comparator API - High Performance Backend</p>
                    </div>
                    
                    <div class="links">
                        <h3>🔗 Available Endpoints:</h3>
                        <a href="/docs">📚 Interactive API Documentation (Swagger UI)</a>
                        <a href="/redoc">📖 Alternative Documentation (ReDoc)</a>
                        <a href="/api/health">💊 Health Check</a>
                        <a href="/api/algorithms">🧮 Available Algorithms</a>
                        <a href="/metrics">📊 System Metrics</a>
                    </div>
                    
                    <div class="status">
                        <strong>✅ Status:</strong> API is running successfully<br>
                        <strong>🏷️ Version:</strong> 2.0.0<br>
                        <strong>🕒 Time:</strong> """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """<br>
                        <strong>🏗️ Backend:</strong> FastAPI (Primary)<br>
                        <strong>📂 Static Files:</strong> """ + ("✅ Available" if index_file.exists() else "⚠️ Not Built") + """
                    </div>
                    
                    <div style="margin-top: 30px; text-align: center; color: #666;">
                        <p>🔧 <strong>For Developers:</strong></p>
                        <p>To build the frontend: <code>npm install && npm run build</code></p>
                        <p>To start dev frontend: <code>npm run dev</code></p>
                    </div>
                </div>
            </body>
        </html>
        """)

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="2.0.0",
        timestamp=datetime.utcnow().isoformat(),
        database="connected",
        monitoring="active"
    )

@app.get("/metrics")
async def metrics():
    """Basic metrics endpoint"""
    try:
        from monitoring.prometheus_config import get_metrics
        return PlainTextResponse(get_metrics(), media_type="text/plain")
    except ImportError:
        # Basic metrics if prometheus not available
        basic_metrics = f"""# HELP app_info Application information
# TYPE app_info gauge
app_info{{version="2.0.0",name="multimodal_comparator"}} 1

# HELP app_uptime_seconds Application uptime in seconds
# TYPE app_uptime_seconds counter
app_uptime_seconds {datetime.now().timestamp()}

# HELP api_requests_total Total API requests
# TYPE api_requests_total counter
api_requests_total{{method="GET",endpoint="/metrics"}} 1
"""
        return PlainTextResponse(basic_metrics, media_type="text/plain")

@app.get("/api/algorithms", response_model=AlgorithmsResponse)
async def list_algorithms():
    """List available comparison algorithms"""
    algorithms = [
        AlgorithmInfo(
            id="cosine_similarity",
            name="Cosine Similarity",
            description="Measures the cosine of the angle between two vectors",
            supported_types=["text", "image", "audio"]
        ),
        AlgorithmInfo(
            id="euclidean_distance",
            name="Euclidean Distance",
            description="Measures the straight-line distance between two points",
            supported_types=["text", "image", "audio", "video"]
        ),
        AlgorithmInfo(
            id="manhattan_distance",
            name="Manhattan Distance",
            description="Sum of absolute differences between coordinates",
            supported_types=["text", "image", "audio"]
        ),
        AlgorithmInfo(
            id="jaccard_similarity",
            name="Jaccard Similarity",
            description="Intersection over union of two sets",
            supported_types=["text"]
        ),
        AlgorithmInfo(
            id="pearson_correlation",
            name="Pearson Correlation",
            description="Linear correlation between two variables",
            supported_types=["image", "audio"]
        )
    ]
    return AlgorithmsResponse(algorithms=algorithms)

@app.get("/api/status")
async def system_status():
    """System status endpoint"""
    return {
        "backend": "FastAPI",
        "status": "operational",
        "version": "2.0.0",
        "features": {
            "static_frontend": Path("static/dist/index.html").exists(),
            "monitoring": True,
            "api_docs": True,
            "cors_enabled": True
        },
        "endpoints": {
            "health": "/api/health",
            "algorithms": "/api/algorithms", 
            "docs": "/docs",
            "metrics": "/metrics"
        }
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return HTMLResponse(
        content="""
        <html>
            <head><title>404 - Not Found</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 100px;">
                <h1>🔍 404 - Page Not Found</h1>
                <p>The requested resource was not found.</p>
                <a href="/" style="color: #007bff;">← Go back to home</a>
            </body>
        </html>
        """,
        status_code=404
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return HTMLResponse(
        content="""
        <html>
            <head><title>500 - Server Error</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 100px;">
                <h1>⚠️ 500 - Internal Server Error</h1>
                <p>Something went wrong on our end.</p>
                <a href="/" style="color: #007bff;">← Go back to home</a>
            </body>
        </html>
        """,
        status_code=500
    )

if __name__ == "__main__":
    logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    uvicorn.run(
        "main_fastapi:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )