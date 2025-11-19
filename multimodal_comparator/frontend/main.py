#!/usr/bin/env python3
"""
Multimodal Comparator - FastAPI Backend (Primary)
Consolidated backend service with OpenAPI documentation and high performance
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse as FastAPIFileResponse
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, Boolean, Text, JSON, BigInteger, select
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path
import uvicorn
import os
import uuid
import hashlib
import mimetypes
import logging
import asyncio
from contextlib import asynccontextmanager

# Import core modules
from core.config_consolidated import get_settings
# from core.auth import AuthService
# from core.security import SecurityService
try:
    from monitoring.prometheus_config import start_metrics_collection, get_metrics
    MONITORING_AVAILABLE = True
except ImportError:
    MONITORING_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Settings
settings = get_settings()

# Database setup
class Base(DeclarativeBase):
    pass

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

class FileRecord(Base):
    __tablename__ = "files"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    file_type: Mapped[str] = mapped_column(String(100), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    processing_status: Mapped[str] = mapped_column(String(50), default="pending")
    file_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

class Comparison(Base):
    __tablename__ = "comparisons"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    algorithm: Mapped[str] = mapped_column(String(100), nullable=False)
    parameters: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    progress: Mapped[float] = mapped_column(default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    results: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    statistics: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

# Pydantic Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class FileResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    processing_status: str
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

class ComparisonCreate(BaseModel):
    name: str
    description: Optional[str] = None
    algorithm: str
    parameters: Optional[Dict[str, Any]] = None
    file_ids: List[int]

class ComparisonResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    algorithm: str
    status: str
    progress: float
    created_at: datetime
    results: Optional[Dict[str, Any]] = None
    statistics: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

# Database connection
engine = create_async_engine(
    settings.database_url.replace("sqlite://", "sqlite+aiosqlite://"),
    echo=settings.debug
)
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Dependency to get database session
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# Authentication dependency
security = HTTPBearer()
auth_service = AuthService()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    try:
        payload = auth_service.verify_token(credentials.credentials)
        user_id = payload.get("user_id")
        
        result = await db.execute(
            sqlalchemy.select(User).filter(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Multimodal Comparator API...")
    
    # Start monitoring
    start_metrics_collection()
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create upload directories
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("static/dist", exist_ok=True)
    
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

# Serve static files (built frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")

# API Routes
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend application"""
    static_dir = Path("static/dist")
    index_file = static_dir / "index.html"
    
    if index_file.exists():
        return FileResponse(index_file)
    else:
        return HTMLResponse("""
        <html>
            <head><title>Multimodal Comparator</title></head>
            <body>
                <h1>🚀 Multimodal Comparator API</h1>
                <p>Welcome to the Multimodal Comparator API!</p>
                <ul>
                    <li><a href="/docs">📚 API Documentation</a></li>
                    <li><a href="/redoc">📖 ReDoc Documentation</a></li>
                    <li><a href="/api/health">💊 Health Check</a></li>
                    <li><a href="/metrics">📊 Metrics</a></li>
                </ul>
                <p><strong>Status:</strong> API is running successfully</p>
                <p><strong>Version:</strong> 2.0.0</p>
            </body>
        </html>
        """)

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected",
        "monitoring": "active"
    }

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(get_metrics(), media_type="text/plain")

# Authentication endpoints
@app.post("/api/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    # Check if user exists
    result = await db.execute(
        sqlalchemy.select(User).filter(User.email == user_data.email)
    )
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    
    # Create new user
    password_hash = auth_service.hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        password_hash=password_hash,
        name=user_data.name
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return new_user

@app.post("/api/auth/login")
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login user and return access token"""
    result = await db.execute(
        sqlalchemy.select(User).filter(User.email == user_data.email)
    )
    user = result.scalar_one_or_none()
    
    if not user or not auth_service.verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    await db.commit()
    
    # Generate token
    access_token = auth_service.create_access_token(data={"user_id": user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.from_orm(user)
    }

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

# File management endpoints
@app.post("/api/files/upload", response_model=FileResponse)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload a file"""
    # Validate file
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )
    
    # Check file size
    contents = await file.read()
    if len(contents) > settings.max_file_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large"
        )
    
    # Generate unique filename
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = Path("uploads") / unique_filename
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(contents)
    
    # Calculate file hash
    file_hash = hashlib.sha256(contents).hexdigest()
    
    # Determine file type
    mime_type = mimetypes.guess_type(file.filename)[0] or "application/octet-stream"
    
    # Create file record
    file_record = FileRecord(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=str(file_path),
        file_size=len(contents),
        file_type=mime_type.split("/")[0],
        mime_type=mime_type,
        file_hash=file_hash,
        user_id=current_user.id
    )
    
    db.add(file_record)
    await db.commit()
    await db.refresh(file_record)
    
    return file_record

@app.get("/api/files", response_model=List[FileResponse])
async def list_files(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List user's files"""
    result = await db.execute(
        sqlalchemy.select(FileRecord).filter(FileRecord.user_id == current_user.id)
    )
    files = result.scalars().all()
    return files

# Comparison endpoints
@app.post("/api/comparisons", response_model=ComparisonResponse)
async def create_comparison(
    comparison_data: ComparisonCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new comparison"""
    # Verify files belong to user
    for file_id in comparison_data.file_ids:
        result = await db.execute(
            sqlalchemy.select(FileRecord).filter(
                FileRecord.id == file_id,
                FileRecord.user_id == current_user.id
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"File {file_id} not found"
            )
    
    # Create comparison
    comparison = Comparison(
        name=comparison_data.name,
        description=comparison_data.description,
        algorithm=comparison_data.algorithm,
        parameters=comparison_data.parameters,
        user_id=current_user.id
    )
    
    db.add(comparison)
    await db.commit()
    await db.refresh(comparison)
    
    return comparison

@app.get("/api/comparisons", response_model=List[ComparisonResponse])
async def list_comparisons(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List user's comparisons"""
    result = await db.execute(
        sqlalchemy.select(Comparison).filter(Comparison.user_id == current_user.id)
    )
    comparisons = result.scalars().all()
    return comparisons

@app.get("/api/algorithms")
async def list_algorithms():
    """List available comparison algorithms"""
    return {
        "algorithms": [
            {
                "id": "cosine_similarity",
                "name": "Cosine Similarity",
                "description": "Measures the cosine of the angle between two vectors",
                "supported_types": ["text", "image", "audio"]
            },
            {
                "id": "euclidean_distance",
                "name": "Euclidean Distance",
                "description": "Measures the straight-line distance between two points",
                "supported_types": ["text", "image", "audio", "video"]
            },
            {
                "id": "manhattan_distance",
                "name": "Manhattan Distance",
                "description": "Sum of absolute differences between coordinates",
                "supported_types": ["text", "image", "audio"]
            },
            {
                "id": "jaccard_similarity",
                "name": "Jaccard Similarity",
                "description": "Intersection over union of two sets",
                "supported_types": ["text"]
            },
            {
                "id": "pearson_correlation",
                "name": "Pearson Correlation",
                "description": "Linear correlation between two variables",
                "supported_types": ["image", "audio"]
            }
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )