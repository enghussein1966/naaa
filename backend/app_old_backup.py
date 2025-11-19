"""
Main FastAPI Application for Medical AI System
"""
import os
import sys
import uvicorn
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Local imports
from .config import config
from .routes import (ai_analysis_routes, user_routes, medical_records_routes, 
                     respiratory_device_routes, medical_imaging_apis, 
                     lab_analysis_apis, biosignals_apis, nlp_medical_apis, 
                     advanced_ai_routes)
from .logging_config import logger
from .audit import audit_logger
from .monitoring import performance_monitor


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


# Include routers
app.include_router(ai_analysis_routes.router)
app.include_router(user_routes.router)
app.include_router(medical_records_routes.router)
app.include_router(respiratory_device_routes.router)

# Include new AI analysis routers
app.include_router(advanced_ai_routes.router)
app.include_router(medical_imaging_apis.router)
app.include_router(lab_analysis_apis.router)
app.include_router(biosignals_apis.router)
app.include_router(nlp_medical_apis.router)


# Pydantic models for health check
class HealthResponse(BaseModel):
    status: str
    message: str


class ModelsInfoResponse(BaseModel):
    success: bool
    models: Dict[str, str]
    total_models: int


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    logger.info("Health check requested")
    return HealthResponse(
        status="ok", 
        message="🚀 Server healthy"
    )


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
    
    logger.info("Models info requested")
    
    return ModelsInfoResponse(
        success=True,
        models=models_info,
        total_models=len(models_info)
    )


# Metrics endpoint
@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(
        content=performance_monitor.get_metrics(),
        media_type=performance_monitor.get_metrics_content_type()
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
                <div>POST /api/respiratory/devices/data</div>
                <div>POST /api/respiratory/devices/pft</div>
                <div>POST /api/respiratory/devices/abg</div>
                <div>POST /api/respiratory/devices/oximetry</div>
                <div>POST /api/respiratory/devices/imaging</div>
                <div>POST /api/respiratory/devices/risk-assessment</div>
                <div><a href="/health">GET /health</a></div>
                <div><a href="/docs">API Documentation</a></div>
            </div>
            <h2>🧠 Loaded Models (auto-refresh)</h2>
            <pre id="models">Loading...</pre>
            <div class="timestamp" id="timestamp"></div>
        </body>
    </html>
    """
    logger.info("Landing page requested")
    return html


if __name__ == "__main__":
    print("🚀 بدء تشغيل خدمة الذكاء الاصطناعي الطبي...")
    print("✅ تم تحميل جميع الخوارزميات العشرة")
    
    # Log system startup
    audit_logger.log_system_event(
        event_type="system_startup",
        description="Medical AI System started successfully",
        severity="info"
    )
    
    uvicorn.run(
        "backend.app:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True
    )
# Import advanced AI routes
from .routes import advanced_ai_apis

# Include advanced AI routes
app.include_router(advanced_ai_apis.router)

logger.info("Advanced AI routes registered successfully")
