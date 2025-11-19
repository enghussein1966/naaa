"""
FastAPI main application for Medical AI System
"""
import sys
import os
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from .mock_ai_logic import (
    mock_lab_data_analysis,
    mock_image_analysis,
    mock_timeseries_analysis,
    mock_anomaly_detection
)
from datetime import datetime
import uuid

# Add current directory to path and import config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import config

# Create FastAPI app
app = FastAPI(
    title="Medical AI System API",
    description="API for medical data analysis and health tracking",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response validation
class LabDataRequest(BaseModel):
    lab_values: Dict[str, float]
    algorithm: Optional[str] = "ensemble"


class ImageAnalysisRequest(BaseModel):
    image: str  # Base64 encoded image


class TimeSeriesRequest(BaseModel):
    time_values: List[float]


class AnomalyDetectionRequest(BaseModel):
    values: List[float]


class AnalysisResponse(BaseModel):
    success: bool
    analysis: Optional[Dict[str, Any]]
    timestamp: str
    job_id: Optional[str] = None


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    result: Optional[Dict[str, Any]]
    error: Optional[str]


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "🚀 Server healthy"}


# Models info endpoint
@app.get("/api/models/info")
async def get_models_info():
    """معلومات عن النماذج المتاحة"""
    models_info = {
        'logistic': 'انحدار لوجستي - للتصنيف الثنائي',
        'random_forest': 'الغابة العشوائية - للتصنيف المتقدم',
        'svm': 'آلة الدعم الشعاعي - للفصل المعقد',
        'knn': 'أقرب الجيران - للتشابه',
        'naive_bayes': 'بايز الساذج - للاحتمالات',
        'decision_tree': 'شجرة القرار - للتفسير الواضح',
        'neural_network': 'شبكة عصبية - للأنماط المعقدة',
        'cnn': 'شبكة تطبيقية - لتحليل الصور',
        'lstm': 'ذاكرة قصيرة طويلة - للبيانات الزمنية',
        'anomaly_detection': 'كشف الشذوذ - للحالات غير العادية'
    }
    
    return {
        'success': True,
        'models': models_info,
        'total_models': len(models_info)
    }


# Basic analysis endpoint (async with background task)
@app.post("/api/analyze/basic", response_model=AnalysisResponse)
async def analyze_basic(
    request: LabDataRequest, 
    background_tasks: BackgroundTasks
):
    """تحليل أساسي للمؤشرات الطبية"""
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # For now, we'll run synchronously but in a real implementation,
    # this would be queued as a background task
    try:
        # START: Implement actual model loading and analysis
        result = mock_lab_data_analysis(
            lab_values=request.lab_values,
            algorithm=request.algorithm
        )
        # END: Implement actual model loading and analysis
        
        return AnalysisResponse(
            success=True,
            analysis=result,
            timestamp=datetime.now().isoformat(),
            job_id=job_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Image analysis endpoint (async with background task)
@app.post("/api/analyze/image", response_model=AnalysisResponse)
async def analyze_image(
    request: ImageAnalysisRequest, 
    background_tasks: BackgroundTasks
):
    """تحليل الصور الطبية"""
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # For now, we'll run synchronously but in a real implementation,
    # this would be queued as a background task
    try:
        # START: Implement actual image analysis
        result = mock_image_analysis(
            image_base64=request.image
        )
        # END: Implement actual image analysis
        
        return AnalysisResponse(
            success=True,
            analysis=result,
            timestamp=datetime.now().isoformat(),
            job_id=job_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Time series analysis endpoint (async with background task)
@app.post("/api/analyze/timeseries", response_model=AnalysisResponse)
async def analyze_timeseries(
    request: TimeSeriesRequest, 
    background_tasks: BackgroundTasks
):
    """تحليل البيانات الزمنية"""
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # For now, we'll run synchronously but in a real implementation,
    # this would be queued as a background task
    try:
        # START: Implement actual time series analysis
        result = mock_timeseries_analysis(
            time_values=request.time_values
        )
        # END: Implement actual time series analysis
        
        return AnalysisResponse(
            success=True,
            analysis=result,
            timestamp=datetime.now().isoformat(),
            job_id=job_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Anomaly detection endpoint (async with background task)
@app.post("/api/analyze/anomaly", response_model=AnalysisResponse)
async def analyze_anomaly(
    request: AnomalyDetectionRequest, 
    background_tasks: BackgroundTasks
):
    """كشف الشذوذ"""
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # For now, we'll run synchronously but in a real implementation,
    # this would be queued as a background task
    try:
        # START: Implement actual anomaly detection
        result = mock_anomaly_detection(
            values=request.values
        )
        # END: Implement actual anomaly detection
        
        return AnalysisResponse(
            success=True,
            analysis=result,
            timestamp=datetime.now().isoformat(),
            job_id=job_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Job status endpoint
@app.get("/api/job/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """Get the status of a background job"""
    # In a real implementation, this would check the task queue
    # For now, we'll return a placeholder response
    return JobStatusResponse(
        job_id=job_id,
        status="completed",
        result={"message": "Job completed successfully"},
        error=None
    )


# Landing page
@app.get("/")
async def home():
    """Landing page with auto-refreshing models info"""
    html = """
    <html>
        <head>
            <meta charset="utf-8">
            <title>🚀 Medical AI System</title>
            <style>
                body { 
                    font-family: Tahoma, Arial, sans-serif; 
                    background-color: #f4f6f8; 
                    color: #333; 
                    padding: 40px; 
                }
                h1 { 
                    color: #2c3e50; 
                    margin-bottom: 8px; 
                }
                pre { 
                    background: #f0f0f0; 
                    padding: 12px; 
                    border-radius: 8px; 
                    overflow: auto; 
                }
                .timestamp { 
                    font-size: 12px; 
                    color: #777; 
                    margin-top: 8px; 
                }
                .links a { 
                    color: #0078d7; 
                    text-decoration: none; 
                }
                .links a:hover { 
                    text-decoration: underline; 
                }
                .links { 
                    margin: 12px 0 20px; 
                }
            </style>
            <script>
                async function updateModelsInfo() {
                    try {
                        const res = await fetch('/api/models/info');
                        const data = await res.json();
                        const formatted = JSON.stringify(data, null, 4);
                        const modelsEl = document.getElementById('models');
                        modelsEl.textContent = formatted;
                        
                        const timeText = 'Last update: ';
                        const time = new Date().toLocaleTimeString();
                        const timestampEl = document.getElementById(
                            'timestamp'
                        );
                        timestampEl.textContent = timeText + time;
                    } catch (err) {
                        const errorText = '❌ Error fetching data: ';
                        const modelsEl = document.getElementById('models');
                        modelsEl.textContent = errorText + err;
                    }
                }
                setInterval(updateModelsInfo, 10000);
                window.onload = updateModelsInfo;
            </script>
        </head>
        <body>
            <h1>🚀 Medical AI System</h1>
            <p>Server running successfully ✅</p>
            <div class="links">
                <div><a href="/api/models/info">GET /api/models/info</a></div>
                <div>POST /api/analyze/basic</div>
                <div>POST /api/analyze/image</div>
                <div>POST /api/analyze/timeseries</div>
                <div>POST /api/analyze/anomaly</div>
                <div><a href="/health">GET /health</a></div>
                <div><a href="/docs">API Documentation</a></div>
            </div>
            <h2>🧠 Loaded Models (auto-refresh)</h2>
            <pre id="models">Loading...</pre>
            <div class="timestamp" id="timestamp"></div>
        </body>
    </html>
    """
    return html


if __name__ == "__main__":
    import uvicorn
    print("🚀 بدء تشغيل خدمة الذكاء الاصطناعي الطبي...")
    print("✅ تم تحميل جميع الخوارزميات العشرة")
    uvicorn.run(
        "backend.fastapi_main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True
    )