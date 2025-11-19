"""
Enhanced Database Connection and Session Management
Provides robust database connectivity with connection pooling and error handling
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from sqlalchemy.pool import StaticPool, QueuePool
from contextlib import contextmanager
from typing import Generator, Optional
import logging
from pathlib import Path

from core.config import get_config
from core.exceptions import DatabaseError, ErrorCode, ErrorHandler
from core.logging import get_logger

logger = get_logger(__name__)

class DatabaseManager:
    """Manages database connections and sessions"""
    
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self._initialized = False
        self.config = get_config()
    
    def initialize(self) -> None:
        """Initialize database connection"""
        if self._initialized:
            return
        
        try:
            logger.info("Initializing database connection")
            
            # Create engine with appropriate configuration
            engine_kwargs = self._get_engine_kwargs()
            self.engine = create_engine(
                self.config.database.url,
                **engine_kwargs
            )
            
            # Set up event listeners
            self._setup_event_listeners()
            
            # Create session factory
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            # Test connection
            self._test_connection()
            
            self._initialized = True
            logger.info("Database connection initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise ErrorHandler.handle_database_error(e, "initialization")
    
    def _get_engine_kwargs(self) -> dict:
        """Get engine configuration based on database type"""
        if self.config.database.type.value == "sqlite":
            # Ensure SQLite directory exists
            db_path = Path(self.config.database.url.replace("sqlite:///", ""))
            db_path.parent.mkdir(parents=True, exist_ok=True)
            
            return {
                "poolclass": StaticPool,
                "connect_args": {
                    "check_same_thread": False,
                    "timeout": 20
                },
                "echo": self.config.debug,
                "pool_pre_ping": True
            }
        else:
            # PostgreSQL configuration
            return {
                "poolclass": QueuePool,
                "pool_size": self.config.database.pool_size,
                "max_overflow": self.config.database.max_overflow,
                "pool_timeout": self.config.database.pool_timeout,
                "pool_pre_ping": True,
                "echo": self.config.debug,
                "connect_args": {
                    "connect_timeout": 10,
                    "application_name": self.config.app_name
                }
            }
    
    def _setup_event_listeners(self):
        """Set up database event listeners"""
        
        @event.listens_for(self.engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            """Set SQLite pragmas for better performance"""
            if "sqlite" in str(self.engine.url):
                cursor = dbapi_connection.cursor()
                # Enable foreign key constraints
                cursor.execute("PRAGMA foreign_keys=ON")
                # Set journal mode for better concurrency
                cursor.execute("PRAGMA journal_mode=WAL")
                # Set synchronous mode for better performance
                cursor.execute("PRAGMA synchronous=NORMAL")
                # Set temp store in memory
                cursor.execute("PRAGMA temp_store=MEMORY")
                # Set cache size (in KB)
                cursor.execute("PRAGMA cache_size=10000")
                cursor.close()
        
        @event.listens_for(self.engine, "connect")
        def log_connection(dbapi_connection, connection_record):
            """Log database connections"""
            logger.debug("Database connection established")
        
        @event.listens_for(self.engine, "checkout")
        def log_checkout(dbapi_connection, connection_record, connection_proxy):
            """Log connection checkout"""
            logger.debug("Database connection checked out from pool")
        
        @event.listens_for(self.engine, "checkin")
        def log_checkin(dbapi_connection, connection_record):
            """Log connection checkin"""
            logger.debug("Database connection returned to pool")
    
    def _test_connection(self):
        """Test database connection"""
        try:
            with self.engine.connect() as connection:
                connection.execute("SELECT 1")
            logger.info("Database connection test successful")
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            raise
    
    def create_tables(self):
        """Create all database tables"""
        if not self._initialized:
            self.initialize()
        
        try:
            logger.info("Creating database tables")
            from database.models import Base
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {str(e)}")
            raise ErrorHandler.handle_database_error(e, "table creation")
    
    def drop_tables(self):
        """Drop all database tables"""
        if not self._initialized:
            self.initialize()
        
        try:
            logger.warning("Dropping all database tables")
            from database.models import Base
            Base.metadata.drop_all(bind=self.engine)
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Failed to drop database tables: {str(e)}")
            raise ErrorHandler.handle_database_error(e, "table dropping")
    
    def get_session(self) -> Session:
        """Get a database session"""
        if not self._initialized:
            self.initialize()
        
        try:
            return self.SessionLocal()
        except Exception as e:
            logger.error(f"Failed to create database session: {str(e)}")
            raise ErrorHandler.handle_database_error(e, "session creation")
    
    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """Provide a transactional scope around a series of operations"""
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database transaction failed: {str(e)}")
            raise ErrorHandler.handle_database_error(e, "transaction")
        finally:
            session.close()
    
    def execute_raw_sql(self, sql: str, params: Optional[dict] = None):
        """Execute raw SQL with parameters"""
        if not self._initialized:
            self.initialize()
        
        try:
            with self.engine.connect() as connection:
                result = connection.execute(sql, params or {})
                return result
        except Exception as e:
            logger.error(f"Failed to execute raw SQL: {str(e)}")
            raise ErrorHandler.handle_database_error(e, "raw SQL execution")
    
    def get_engine_info(self) -> dict:
        """Get database engine information"""
        if not self._initialized:
            return {"status": "not_initialized"}
        
        pool = self.engine.pool
        return {
            "url": str(self.engine.url).replace(self.engine.url.password, "***") if self.engine.url.password else str(self.engine.url),
            "driver": self.engine.driver,
            "pool_size": getattr(pool, 'size', None),
            "checked_in": getattr(pool, 'checkedin', None),
            "checked_out": getattr(pool, 'checkedout', None),
            "overflow": getattr(pool, 'overflow', None),
            "initialized": self._initialized
        }
    
    def close_all_connections(self):
        """Close all database connections"""
        if self.engine:
            logger.info("Closing all database connections")
            self.engine.dispose()
            logger.info("All database connections closed")

# Global database manager instance
_db_manager: Optional[DatabaseManager] = None

def get_database_manager() -> DatabaseManager:
    """Get the global database manager instance"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager

def init_database() -> DatabaseManager:
    """Initialize the database"""
    db_manager = get_database_manager()
    db_manager.initialize()
    db_manager.create_tables()
    return db_manager

def get_db_session() -> Session:
    """Get a database session - for FastAPI dependency injection"""
    return get_database_manager().get_session()

def get_db() -> Generator[Session, None, None]:
    """Get a database session with automatic cleanup - for FastAPI dependency injection"""
    db = get_db_session()
    try:
        yield db
    finally:
        db.close()

# Context manager for easy session handling
session_scope = get_database_manager().session_scope

# Convenience functions
def create_tables():
    """Create all database tables"""
    get_database_manager().create_tables()

def drop_tables():
    """Drop all database tables"""
    get_database_manager().drop_tables()

def close_connections():
    """Close all database connections"""
    get_database_manager().close_all_connections()

def get_engine_info() -> dict:
    """Get database engine information"""
    return get_database_manager().get_engine_info()