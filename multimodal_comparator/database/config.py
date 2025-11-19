"""
Database configuration and connection management for the Admin Training Dashboard.
Handles database connections, session management, and configuration.
"""

import os
from typing import Optional, Generator
from contextlib import contextmanager
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool, QueuePool
import logging

from .models import Base

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Database configuration and connection management"""
    
    def __init__(self, database_url: Optional[str] = None):
        # Get database URL from environment or use default
        self.database_url = database_url or os.getenv(
            'DATABASE_URL', 
            'sqlite:///./training_dashboard.db'
        )
        
        # Database engine configuration
        self.engine_config = self._get_engine_config()
        
        # Create engine
        self.engine = create_engine(
            self.database_url,
            **self.engine_config
        )
        
        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        logger.info(f"Database initialized with URL: {self._mask_db_url()}")
    
    def _get_engine_config(self) -> dict:
        """Get database engine configuration based on database type"""
        config = {
            'echo': os.getenv('DB_ECHO', 'false').lower() == 'true',
            'future': True
        }
        
        if 'sqlite' in self.database_url:
            # SQLite configuration
            config.update({
                'poolclass': StaticPool,
                'connect_args': {
                    'check_same_thread': False,
                    'timeout': 30
                }
            })
        elif 'postgresql' in self.database_url:
            # PostgreSQL configuration
            config.update({
                'poolclass': QueuePool,
                'pool_size': int(os.getenv('DB_POOL_SIZE', '5')),
                'max_overflow': int(os.getenv('DB_MAX_OVERFLOW', '10')),
                'pool_timeout': int(os.getenv('DB_POOL_TIMEOUT', '30')),
                'pool_recycle': int(os.getenv('DB_POOL_RECYCLE', '3600')),
                'pool_pre_ping': True
            })
        elif 'mysql' in self.database_url:
            # MySQL configuration
            config.update({
                'poolclass': QueuePool,
                'pool_size': int(os.getenv('DB_POOL_SIZE', '5')),
                'max_overflow': int(os.getenv('DB_MAX_OVERFLOW', '10')),
                'pool_timeout': int(os.getenv('DB_POOL_TIMEOUT', '30')),
                'pool_recycle': int(os.getenv('DB_POOL_RECYCLE', '3600')),
                'pool_pre_ping': True,
                'connect_args': {
                    'charset': 'utf8mb4',
                    'connect_timeout': 60
                }
            })
        
        return config
    
    def _mask_db_url(self) -> str:
        """Mask sensitive information in database URL for logging"""
        if '://' not in self.database_url:
            return self.database_url
        
        parts = self.database_url.split('://')
        if len(parts) != 2:
            return self.database_url
        
        scheme, rest = parts
        if '@' in rest:
            credentials, host_db = rest.split('@', 1)
            if ':' in credentials:
                user, password = credentials.split(':', 1)
                masked_credentials = f"{user}:{'*' * len(password)}"
                return f"{scheme}://{masked_credentials}@{host_db}"
        
        return self.database_url
    
    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Get database session with automatic cleanup"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    def get_session_sync(self) -> Session:
        """Get database session for synchronous operations"""
        return self.SessionLocal()
    
    def create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created")
    
    def drop_tables(self):
        """Drop all database tables (DANGEROUS!)"""
        Base.metadata.drop_all(bind=self.engine)
        logger.warning("Database tables dropped")
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.engine.connect() as conn:
                conn.execute("SELECT 1")
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def get_engine_info(self) -> dict:
        """Get database engine information"""
        return {
            'url': self._mask_db_url(),
            'driver': self.engine.driver,
            'dialect': str(self.engine.dialect),
            'pool_size': getattr(self.engine.pool, 'size', 'N/A'),
            'pool_timeout': getattr(self.engine.pool, 'timeout', 'N/A'),
            'pool_overflow': getattr(self.engine.pool, 'overflow', 'N/A')
        }

# Global database instance
_db_instance: Optional[DatabaseConfig] = None

def get_database() -> DatabaseConfig:
    """Get global database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseConfig()
    return _db_instance

def initialize_database(database_url: Optional[str] = None) -> DatabaseConfig:
    """Initialize database with optional custom URL"""
    global _db_instance
    _db_instance = DatabaseConfig(database_url)
    return _db_instance

def get_db_session() -> Generator[Session, None, None]:
    """Dependency for FastAPI to get database session"""
    db = get_database()
    with db.get_session() as session:
        yield session

# Health check functions
def check_database_health() -> dict:
    """Check database health and return status"""
    db = get_database()
    
    try:
        # Test basic connection
        connection_ok = db.test_connection()
        
        # Get connection pool info
        engine_info = db.get_engine_info()
        
        # Test a simple query
        with db.get_session() as session:
            result = session.execute("SELECT COUNT(*) as count FROM users").fetchone()
            user_count = result[0] if result else 0
        
        return {
            'status': 'healthy' if connection_ok else 'unhealthy',
            'connection': connection_ok,
            'engine_info': engine_info,
            'user_count': user_count,
            'timestamp': os.time.time()
        }
    
    except Exception as e:
        return {
            'status': 'unhealthy',
            'connection': False,
            'error': str(e),
            'timestamp': os.time.time()
        }

def get_database_stats() -> dict:
    """Get comprehensive database statistics"""
    db = get_database()
    
    try:
        with db.get_session() as session:
            # Count records in each table
            stats = {}
            
            # Import models to get table information
            from .models import (
                User, Role, Plan, Dataset, File, 
                TrainingJob, ModelArtifact, AuditLog, SystemConfig
            )
            
            models = [User, Role, Plan, Dataset, File, TrainingJob, ModelArtifact, AuditLog, SystemConfig]
            
            for model in models:
                try:
                    count = session.query(model).count()
                    stats[model.__tablename__] = count
                except Exception as e:
                    stats[model.__tablename__] = f"Error: {e}"
            
            # Additional statistics
            stats['database_info'] = db.get_engine_info()
            stats['health'] = check_database_health()
            
            return stats
    
    except Exception as e:
        return {'error': str(e)}

# Environment-specific configurations
class DatabaseEnvironments:
    """Database configurations for different environments"""
    
    @staticmethod
    def development() -> str:
        """Development database configuration"""
        return "sqlite:///./dev_training_dashboard.db"
    
    @staticmethod
    def testing() -> str:
        """Testing database configuration"""
        return "sqlite:///:memory:"
    
    @staticmethod
    def production() -> str:
        """Production database configuration"""
        return os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/training_dashboard')
    
    @staticmethod
    def get_for_environment(env: str) -> str:
        """Get database URL for specific environment"""
        env_configs = {
            'development': DatabaseEnvironments.development(),
            'testing': DatabaseEnvironments.testing(),
            'production': DatabaseEnvironments.production()
        }
        return env_configs.get(env, DatabaseEnvironments.development())

# Database utilities
class DatabaseUtilities:
    """Utility functions for database operations"""
    
    @staticmethod
    def backup_database(backup_path: str):
        """Create database backup (implementation depends on database type)"""
        db = get_database()
        
        if 'sqlite' in db.database_url:
            # SQLite backup
            import shutil
            db_path = db.database_url.replace('sqlite:///', '')
            shutil.copy2(db_path, backup_path)
            logger.info(f"SQLite database backed up to: {backup_path}")
        else:
            # For other databases, implement using pg_dump, mysqldump, etc.
            logger.warning("Backup not implemented for this database type")
    
    @staticmethod
    def cleanup_old_records(days: int = 90):
        """Clean up old records from audit log and temporary data"""
        db = get_database()
        
        with db.get_session() as session:
            from datetime import datetime, timedelta
            from .models import AuditLog
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Clean up old audit logs
            deleted_count = session.query(AuditLog).filter(
                AuditLog.created_at < cutoff_date
            ).delete()
            
            logger.info(f"Cleaned up {deleted_count} old audit log entries")
    
    @staticmethod
    def optimize_database():
        """Optimize database performance (implementation depends on database type)"""
        db = get_database()
        
        if 'sqlite' in db.database_url:
            with db.engine.connect() as conn:
                conn.execute("VACUUM")
                conn.execute("ANALYZE")
                logger.info("SQLite database optimized")
        elif 'postgresql' in db.database_url:
            with db.engine.connect() as conn:
                conn.execute("VACUUM ANALYZE")
                logger.info("PostgreSQL database optimized")
        else:
            logger.warning("Optimization not implemented for this database type")

# Export commonly used items
__all__ = [
    'DatabaseConfig',
    'get_database',
    'initialize_database',
    'get_db_session',
    'check_database_health',
    'get_database_stats',
    'DatabaseEnvironments',
    'DatabaseUtilities'
]