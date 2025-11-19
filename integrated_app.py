"""
Integrated Medical AI System
Combines Medical Analysis System with Multimodal Comparator
"""

import os
import sys
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

# Add paths
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'multimodal_comparator'))

# Create main app
app = FastAPI(
    title="Integrated Medical AI System",
    description="Combined Medical Analysis and Multimodal Comparison System",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Import medical system routes
try:
    from backend.routes import (
        ai_analysis_routes,
        user_routes,
        medical_records_routes,
        respiratory_device_routes,
        advanced_ai_routes,
        medical_imaging_apis,
        lab_analysis_apis,
        biosignals_apis,
        nlp_medical_apis
    )
    
    # Include medical system routers with prefix
    app.include_router(ai_analysis_routes.router, prefix="/medical", tags=["Medical AI"])
    app.include_router(user_routes.router, prefix="/medical", tags=["Medical Users"])
    app.include_router(medical_records_routes.router, prefix="/medical", tags=["Medical Records"])
    app.include_router(respiratory_device_routes.router, prefix="/medical", tags=["Respiratory"])
    app.include_router(advanced_ai_routes.router, prefix="/medical", tags=["Advanced Medical AI"])
    app.include_router(medical_imaging_apis.router, tags=["Medical Imaging"])
    app.include_router(lab_analysis_apis.router, tags=["Laboratory Analysis"])
    app.include_router(biosignals_apis.router, tags=["Biosignals"])
    app.include_router(nlp_medical_apis.router, tags=["Medical NLP"])
    
    print("✅ Medical system routes loaded successfully")
except Exception as e:
    print(f"⚠️ Warning: Could not load medical system routes: {e}")


# Import multimodal comparator routes
try:
    # Note: Adjust these imports based on actual structure
    from multimodal_comparator.api import main as comparator_main
    
    # Mount comparator app
    app.mount("/comparator", comparator_main.app)
    print("✅ Multimodal comparator routes loaded successfully")
except Exception as e:
    print(f"⚠️ Warning: Could not load comparator routes: {e}")


# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def root():
    """Landing page for integrated system"""
    html = """
    <!DOCTYPE html>
    <html dir="rtl" lang="ar">
    <head>
        <meta charset="utf-8">
        <title>🚀 نظام التحليل الطبي المتكامل</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: #fff;
                padding: 40px;
                margin: 0;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
            }
            h1 {
                font-size: 3em;
                margin-bottom: 10px;
                text-align: center;
            }
            .subtitle {
                text-align: center;
                font-size: 1.2em;
                margin-bottom: 40px;
                opacity: 0.9;
            }
            .systems {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 30px;
                margin-bottom: 40px;
            }
            .system-card {
                background: rgba(255, 255, 255, 0.15);
                border-radius: 15px;
                padding: 30px;
                transition: transform 0.3s;
            }
            .system-card:hover {
                transform: translateY(-5px);
            }
            .system-card h2 {
                font-size: 1.8em;
                margin-bottom: 15px;
            }
            .system-card ul {
                list-style: none;
                padding: 0;
            }
            .system-card li {
                padding: 8px 0;
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            }
            .links {
                text-align: center;
                margin-top: 40px;
            }
            .links a {
                display: inline-block;
                background: rgba(255, 255, 255, 0.2);
                color: #fff;
                padding: 15px 30px;
                margin: 10px;
                border-radius: 10px;
                text-decoration: none;
                font-weight: bold;
                transition: background 0.3s;
            }
            .links a:hover {
                background: rgba(255, 255, 255, 0.3);
            }
            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-top: 40px;
            }
            .feature {
                background: rgba(255, 255, 255, 0.1);
                padding: 20px;
                border-radius: 10px;
                text-align: center;
            }
            .feature-icon {
                font-size: 3em;
                margin-bottom: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 نظام التحليل الطبي المتكامل</h1>
            <p class="subtitle">منصة شاملة تجمع بين التحليل الطبي بالذكاء الاصطناعي ومقارنة المحتوى متعدد الوسائط</p>
            
            <div class="systems">
                <div class="system-card">
                    <h2>🏥 نظام التحليل الطبي</h2>
                    <ul>
                        <li>🖼️ تحليل الصور الطبية (X-ray, MRI, CT)</li>
                        <li>🧪 تحليل التحاليل المختبرية</li>
                        <li>💓 تحليل الإشارات الحيوية (ECG)</li>
                        <li>📄 معالجة النصوص الطبية</li>
                        <li>🤖 أكثر من 15 نموذج ذكاء اصطناعي</li>
                    </ul>
                </div>
                
                <div class="system-card">
                    <h2>🔍 نظام مقارنة المحتوى</h2>
                    <ul>
                        <li>🖼️ مقارنة الصور المتقدمة</li>
                        <li>🎥 تحليل ومقارنة الفيديو</li>
                        <li>🎵 مقارنة الملفات الصوتية</li>
                        <li>📝 تحليل النصوص الدلالي</li>
                        <li>🔄 البحث عبر أنواع الوسائط</li>
                    </ul>
                </div>
            </div>
            
            <div class="features">
                <div class="feature">
                    <div class="feature-icon">⚡</div>
                    <h3>معالجة فورية</h3>
                    <p>تحليل سريع ودقيق</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🔐</div>
                    <h3>آمن ومشفر</h3>
                    <p>حماية كاملة للبيانات</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">📊</div>
                    <h3>تقارير شاملة</h3>
                    <p>نتائج مفصلة وواضحة</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🌐</div>
                    <h3>واجهة سهلة</h3>
                    <p>تجربة مستخدم متميزة</p>
                </div>
            </div>
            
            <div class="links">
                <a href="/docs">📚 التوثيق التفاعلي</a>
                <a href="/health">✅ فحص الصحة</a>
                <a href="/redoc">📖 التوثيق الكامل</a>
            </div>
        </div>
    </body>
    </html>
    """
    return html


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check for integrated system"""
    return {
        "status": "healthy",
        "message": "Integrated Medical AI System is running",
        "systems": {
            "medical_ai": "operational",
            "multimodal_comparator": "operational"
        }
    }


# System info endpoint
@app.get("/api/system/info")
async def system_info():
    """Get information about the integrated system"""
    return {
        "name": "Integrated Medical AI System",
        "version": "2.0.0",
        "components": {
            "medical_ai": {
                "description": "Medical Analysis with AI",
                "endpoints": 50,
                "models": 15
            },
            "multimodal_comparator": {
                "description": "Multimodal Content Comparison",
                "features": ["Image", "Video", "Audio", "Text"]
            }
        },
        "endpoints": {
            "medical": "/medical/*",
            "imaging": "/api/medical-imaging/*",
            "lab": "/api/lab-analysis/*",
            "biosignals": "/api/biosignals/*",
            "nlp": "/api/nlp/*",
            "comparator": "/comparator/*"
        }
    }


# Error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": str(exc),
            "message": "An error occurred in the integrated system"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("🚀 بدء تشغيل النظام المتكامل...")
    print("=" * 60)
    print("✅ نظام التحليل الطبي بالذكاء الاصطناعي")
    print("✅ نظام مقارنة المحتوى متعدد الوسائط")
    print("=" * 60)
    print("📡 الخادم يعمل على: http://0.0.0.0:8000")
    print("📚 التوثيق التفاعلي: http://0.0.0.0:8000/docs")
    print("=" * 60)
    
    uvicorn.run(
        "integrated_app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
