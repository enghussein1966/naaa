"""
Enhanced Backend API with Comprehensive Features
Provides robust API endpoints with proper error handling, validation, and performance monitoring
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.security.utils import get_authorization_scheme_param
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import asyncio
import uuid
from pathlib import Path
import time
from contextlib import asynccontextmanager

from core.config import get_config
from core.logging import get_logger
from core.exceptions import BaseAppException, ErrorHandler, APIError, ValidationError
from database.connection import get_db, init_database
from database.models import MediaItem, Comparison, ProcessingJob
from backend.services.media_service import MediaService
from backend.services.comparison_service import ComparisonService
from backend.services.embedding_service import EmbeddingService
from backend.services.validation import RequestValidator

# Import security components
from backend.api.security import security_router
from core.rate_limiter import security_middleware
from core.audit import security_monitor, SecurityEventType
from core.encryption import encryption_service

# Initialize components
config = get_config()
logger = get_logger(__name__)

# Service instances
media_service = MediaService()
comparison_service = ComparisonService()
embedding_service = EmbeddingService()
validator = RequestValidator()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("Starting API server...")
    try:
        init_database()
        logger.info("Database initialized")
        
        # Initialize security services
        await security_middleware.initialize()
        logger.info("Security middleware initialized")
        
        # Start security monitoring
        security_monitor.start_monitoring()
        logger.info("Security monitoring started")
        
        # Perform key rotation if needed
        encryption_service.rotate_encryption_keys()
        logger.info("Encryption service initialized")
        
        yield
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    finally:
        # Shutdown
        logger.info("Shutting down API server...")
        
        # Stop security monitoring
        security_monitor.stop_monitoring()
        
        from database.connection import close_connections
        close_connections()
        logger.info("API server shutdown complete")

# Create FastAPI application
app = FastAPI(
    title=config.app_name + " API",
    version=config.app_version,
    description="Backend API for Multimodal Comparator with comprehensive media analysis",
    docs_url="/docs" if config.debug else None,
    redoc_url="/redoc" if config.debug else None,
    lifespan=lifespan
)

# Add security middleware
if not config.debug:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", config.api.host]
    )

# Add CORS middleware with security headers
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.api.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Add security middleware
@app.middleware("http")
async def security_middleware_handler(request: Request, call_next):
    """Apply security middleware to all requests"""
    try:
        # Apply rate limiting and security checks
        security_result = await security_middleware.process_request(request)
        
        if not security_result["allowed"]:
            # Log security violation
            security_monitor.log_event(
                SecurityEventType.RATE_LIMIT_EXCEEDED,
                ip_address=request.client.host,
                user_agent=request.headers.get("user-agent"),
                details=security_result
            )
            
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded"}
            )
        
        # Process request
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response
        
    except Exception as e:
        logger.error(f"Security middleware error: {e}")
        return await call_next(request)

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # Log performance metrics
    if process_time > 1.0:  # Log slow requests
        logger.warning(f"Slow request: {request.url.path} took {process_time:.2f}s")
    
    return response

# Include security router
app.include_router(security_router)

# Global exception handler
@app.exception_handler(BaseAppException)
async def handle_app_exception(request: Request, exc: BaseAppException):
    logger.error(f"Application error: {exc}")
    
    if isinstance(exc, APIError):
        status_code = exc.status_code
    else:
        status_code = 500
    
    return JSONResponse(
        status_code=status_code,
        content=ErrorHandler.create_error_response(exc)
    )

@app.exception_handler(Exception)
async def handle_general_exception(request: Request, exc: Exception):
    logger.error(f"Unexpected error: {exc}")
    
    app_exc = BaseAppException(
        message="Internal server error",
        cause=exc
    )
    
    return JSONResponse(
        status_code=500,
        content=ErrorHandler.create_error_response(app_exc)
    )

# Health and status endpoints
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": config.app_name + " API",
        "version": config.app_version,
        "status": "operational",
        "environment": config.environment.value,
        "docs_url": "/docs" if config.debug else None
    }

@app.get("/health")
async def health_check():
    """Comprehensive health check"""
    try:
        # Check database connectivity
        from database.connection import get_engine_info
        db_info = get_engine_info()
        
        # Check service status
        services_status = {
            "media_service": media_service.get_status(),
            "comparison_service": comparison_service.get_status(),
            "embedding_service": embedding_service.get_status()
        }
        
        return {
            "status": "healthy",
            "timestamp": time.time(),
            "database": db_info,
            "services": services_status,
            "config": {
                "debug": config.debug,
                "environment": config.environment.value
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")

# Media management endpoints with real-time processing
@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """Upload and process media file with real-time pipeline"""
    try:
        # Validate request
        file_content = await file.read()
        validation_result = validator.validate_file_upload(
            file_content, file.filename, file.content_type
        )
        
        # Save file
        await file.seek(0)  # Reset file pointer
        media_item = await media_service.save_uploaded_file(file, db)
        
        # Submit to real-time pipeline for feature extraction
        from core.pipeline import submit_feature_extraction_task
        task_id = await submit_feature_extraction_task(
            file_path=media_item.file_path,
            file_type=media_item.file_type,
            algorithm="auto",
            media_item_id=media_item.id
        )
        
        return {
            "success": True,
            "media_item": {
                "id": media_item.id,
                "filename": media_item.file_name,
                "type": media_item.file_type,
                "size": media_item.file_size,
                "created_at": media_item.created_at.isoformat()
            },
            "processing": {
                "task_id": task_id,
                "status": "submitted",
                "message": "File uploaded and processing started"
            }
        }
    
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail="Upload failed")

@app.get("/media")
async def list_media(
    skip: int = 0,
    limit: int = 100,
    file_type: Optional[str] = None,
    tags: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List media items with advanced filtering"""
    try:
        # Parse tags
        tag_list = [tag.strip() for tag in tags.split(',')] if tags else None
        
        # Get media items
        media_items = media_service.list_media_items(
            db, skip=skip, limit=limit, file_type=file_type, tags=tag_list
        )
        
        # Build response with enhanced metadata
        items = []
        for item in media_items:
            item_data = {
                "id": item.id,
                "filename": item.file_name,
                "type": item.file_type,
                "size": item.file_size,
                "created_at": item.created_at.isoformat(),
                "metadata": item.metadata,
                "tags": item.tag_list,
                "access_count": item.access_count,
                "is_processed": item.is_processed
            }
            items.append(item_data)
        
        return {
            "success": True,
            "items": items,
            "total": len(items),
            "pagination": {
                "skip": skip,
                "limit": limit,
                "has_more": len(items) == limit
            }
        }
    
    except Exception as e:
        logger.error(f"Error listing media: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/media/{media_id}")
async def get_media(
    media_id: int,
    db: Session = Depends(get_db_session)
):
    """Get media item details"""
    try:
        media_item = media_service.get_media_item(db, media_id)
        if not media_item:
            raise HTTPException(status_code=404, detail="Media not found")
        
        return {
            "id": media_item.id,
            "filename": media_item.file_name,
            "type": media_item.file_type,
            "size": media_item.file_size,
            "path": media_item.file_path,
            "created_at": media_item.created_at.isoformat(),
            "metadata": media_item.metadata
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting media: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Real-time comparison endpoints
@app.post("/compare")
async def compare_media(
    source_id: int,
    target_id: int,
    algorithm: Optional[str] = None,
    priority: int = 5,
    db: Session = Depends(get_db)
):
    """Compare two media items using real-time pipeline"""
    try:
        # Validate request
        validation_result = validator.validate_comparison_request(source_id, target_id, algorithm)
        
        # Get media items
        source_media = media_service.get_media_item(db, source_id)
        target_media = media_service.get_media_item(db, target_id)
        
        if not source_media or not target_media:
            raise HTTPException(status_code=404, detail="Media item not found")
        
        if source_media.file_type != target_media.file_type:
            raise HTTPException(status_code=400, detail="Media types must match for comparison")
        
        # Submit to real-time pipeline
        from core.pipeline import submit_comparison_task
        task_id = await submit_comparison_task(
            source_path=source_media.file_path,
            target_path=target_media.file_path,
            file_type=source_media.file_type,
            algorithm=algorithm or "auto",
            source_media_id=source_id,
            target_media_id=target_id,
            priority=priority
        )
        
        return {
            "success": True,
            "comparison": {
                "task_id": task_id,
                "source_id": source_id,
                "target_id": target_id,
                "algorithm": algorithm or "auto",
                "status": "submitted",
                "priority": priority
            },
            "message": "Comparison task submitted to real-time pipeline"
        }
    
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Comparison failed: {e}")
        raise HTTPException(status_code=500, detail="Comparison failed")

# Pipeline and performance monitoring endpoints
@app.get("/pipeline/status")
async def get_pipeline_status():
    """Get real-time pipeline status"""
    try:
        from core.pipeline import get_pipeline
        pipeline = get_pipeline()
        stats = pipeline.get_statistics()
        
        return {
            "success": True,
            "pipeline": stats,
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"Pipeline status error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get pipeline status")

@app.get("/pipeline/task/{task_id}")
async def get_task_status(task_id: str):
    """Get specific task status"""
    try:
        from core.pipeline import get_pipeline
        pipeline = get_pipeline()
        task = await pipeline.get_task_status(task_id)
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        return {
            "success": True,
            "task": {
                "task_id": task.task_id,
                "stage": task.stage.value,
                "status": task.status.value,
                "progress": 1.0 if task.is_complete else 0.5,
                "created_at": task.created_at.isoformat(),
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "duration": task.duration,
                "error_message": task.error_message,
                "retry_count": task.retry_count
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Task status error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get task status")

@app.get("/performance/stats")
async def get_performance_stats():
    """Get comprehensive performance statistics"""
    try:
        from core.performance import get_performance_stats
        from core.cache import cache_stats
        
        perf_stats = get_performance_stats()
        cache_statistics = cache_stats()
        
        return {
            "success": True,
            "performance": perf_stats,
            "cache": cache_statistics,
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"Performance stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get performance stats")

@app.post("/performance/optimize")
async def optimize_performance():
    """Trigger performance optimization"""
    try:
        from core.performance import optimize_performance
        optimizations = optimize_performance()
        
        return {
            "success": True,
            "optimizations_applied": optimizations,
            "message": f"Applied {len(optimizations)} optimizations"
        }
    except Exception as e:
        logger.error(f"Performance optimization error: {e}")
        raise HTTPException(status_code=500, detail="Failed to optimize performance")

# Cache management endpoints
@app.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    try:
        from core.cache import cache_stats
        stats = cache_stats()
        
        return {
            "success": True,
            "cache": stats,
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"Cache stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cache stats")

@app.post("/cache/clear")
async def clear_cache(cache_type: Optional[str] = None):
    """Clear cache"""
    try:
        from core.cache import get_cache_manager
        cache_manager = get_cache_manager()
        
        if cache_type:
            # Clear specific cache backend
            if cache_type in cache_manager._backends:
                await cache_manager._backends[cache_type].clear()
                message = f"Cleared {cache_type} cache"
            else:
                raise HTTPException(status_code=400, detail=f"Unknown cache type: {cache_type}")
        else:
            # Clear all caches
            await cache_manager.clear_all()
            message = "Cleared all caches"
        
        return {
            "success": True,
            "message": message
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cache clear error: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear cache")

# Startup event handler
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        # Start performance monitoring
        from core.performance import start_performance_monitoring
        start_performance_monitoring()
        
        # Start processing pipeline
        from core.pipeline import start_pipeline
        await start_pipeline()
        
        logger.info("All services started successfully")
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    try:
        # Stop pipeline
        from core.pipeline import stop_pipeline
        await stop_pipeline()
        
        # Stop performance monitoring
        from core.performance import stop_performance_monitoring
        stop_performance_monitoring()
        
        logger.info("All services stopped successfully")
    except Exception as e:
        logger.error(f"Shutdown error: {e}")

@app.post("/extract-features/{media_id}")
async def extract_features(
    media_id: int,
    feature_type: str = "all",
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db_session)
):
    """Extract features/embeddings from media"""
    try:
        media_item = media_service.get_media_item(db, media_id)
        if not media_item:
            raise HTTPException(status_code=404, detail="Media not found")
        
        job_id = str(uuid.uuid4())
        
        # Start feature extraction in background
        background_tasks.add_task(
            embedding_service.extract_features,
            media_item, feature_type, job_id, db
        )
        
        return {
            "job_id": job_id,
            "status": "started",
            "message": "Feature extraction started"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting feature extraction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Training endpoints
@app.post("/training/start")
async def start_training(
    file_paths: List[str],
    config: Dict[str, Any],
    session_name: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db_session)
):
    """Start a training session"""
    try:
        job_id = str(uuid.uuid4())
        
        # Start training in background
        background_tasks.add_task(
            training_service.start_training_session,
            file_paths, config, db, session_name
        )
        
        return {
            "job_id": job_id,
            "status": "started",
            "message": "Training session started"
        }
    
    except Exception as e:
        logger.error(f"Error starting training: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/training/sessions")
async def list_training_sessions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db_session)
):
    """List training sessions"""
    try:
        sessions = training_service.get_training_sessions(db, skip=skip, limit=limit)
        
        return {
            "sessions": [
                {
                    "id": session.id,
                    "name": session.session_name,
                    "status": session.status,
                    "total_files": session.total_files,
                    "processed_files": session.processed_files,
                    "success_rate": session.success_rate,
                    "start_time": session.start_time.isoformat()
                }
                for session in sessions
            ]
        }
    
    except Exception as e:
        logger.error(f"Error listing training sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )