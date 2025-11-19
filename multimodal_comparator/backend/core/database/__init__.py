"""
Database configuration and initialization for Multimodal Comparator.
"""
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from backend.database.models import Base
from backend.core.config import get_config

# Get configuration
config = get_config()

# Create directories
os.makedirs(config.data_dir, exist_ok=True)
os.makedirs(config.uploads_dir, exist_ok=True)

# Database URL with proper path handling
if config.database.type.value == "sqlite":
    # Use absolute path for SQLite
    db_path = config.data_dir / "multimodal_comparator.db"
    DATABASE_URL = f"sqlite:///{db_path}"
    ASYNC_DATABASE_URL = f"sqlite+aiosqlite:///{db_path}"
else:
    # PostgreSQL URLs
    DATABASE_URL = config.database.url
    ASYNC_DATABASE_URL = config.database.url.replace("postgresql://", "postgresql+asyncpg://")

# Create synchronous engine
engine = create_engine(
    DATABASE_URL,
    pool_size=config.database.pool_size,
    max_overflow=config.database.max_overflow,
    echo=config.debug
)

# Create async engine
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=config.debug
)

# Session makers
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
AsyncSessionLocal = sessionmaker(
    async_engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

def create_database():
    """Create database tables."""
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")

def get_db():
    """Get database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_async_db():
    """Get async database session dependency."""
    async with AsyncSessionLocal() as session:
        yield session