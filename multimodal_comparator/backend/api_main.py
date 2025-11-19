"""
FastAPI application entry point for Multimodal Comparator.
Serves both API endpoints and static frontend files.
"""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager

from backend.core.config import settings
from backend.core.database import create_database
from backend.api.routers import auth, users, files, comparisons, training, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("🚀 Starting Multimodal Comparator API...")
    
    # Initialize database
    create_database()
    print("✅ Database initialized")
    
    # Create upload directories
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.MODEL_CACHE_DIR, exist_ok=True)
    print("✅ Upload directories created")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down Multimodal Comparator API...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)

# Add security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] if settings.DEBUG else ["localhost", "127.0.0.1"]
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=settings.CORS_CREDENTIALS,
    allow_methods=settings.CORS_METHODS_LIST,
    allow_headers=settings.CORS_HEADERS_LIST,
)

# Include API routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(files.router, prefix="/api/files", tags=["files"])
app.include_router(comparisons.router, prefix="/api/comparisons", tags=["comparisons"])
app.include_router(training.router, prefix="/api/training", tags=["training"])


# Serve static frontend files
frontend_dist_path = "../frontend/dist"
if os.path.exists(frontend_dist_path):
    # Mount static files
    app.mount("/static", StaticFiles(directory=f"{frontend_dist_path}/static"), name="static")
    app.mount("/assets", StaticFiles(directory=f"{frontend_dist_path}/assets"), name="assets")
    
    @app.get("/{path:path}", response_class=HTMLResponse, include_in_schema=False)
    async def serve_frontend(request: Request, path: str):
        """Serve frontend SPA - all routes go to index.html."""
        # Serve index.html for all non-API routes
        if not path.startswith("api/"):
            index_path = os.path.join(frontend_dist_path, "index.html")
            if os.path.exists(index_path):
                with open(index_path, "r", encoding="utf-8") as f:
                    return HTMLResponse(content=f.read())
        
        # Return 404 for other routes
        return HTMLResponse(content="<h1>404 - Page Not Found</h1>", status_code=404)


# Root redirect
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def root():
    """Root endpoint - serve frontend."""
    index_path = os.path.join(frontend_dist_path, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    
    return HTMLResponse(
        content="""
        <html>
            <head><title>Multimodal Comparator</title></head>
            <body>
                <h1>🚀 Multimodal Comparator API</h1>
                <p>Frontend not found. Please build the frontend first:</p>
                <pre>cd frontend && npm run build</pre>
                <p><a href="/api/docs">API Documentation</a></p>
            </body>
        </html>
        """
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "api_main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )