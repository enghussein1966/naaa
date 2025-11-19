#!/usr/bin/env python3
"""
Cross-Platform Database System
نظام قاعدة البيانات المتكامل لجميع المنصات
"""

import asyncio
import aiosqlite
import asyncpg
import motor.motor_asyncio
import sqlite3
import psycopg2
import pymongo
import redis
import json
import logging
import hashlib
import hmac
import base64
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
import threading
import queue
import time

# Database drivers
import sqlalchemy
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseType(Enum):
    """Database types enumeration"""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"
    MONGODB = "mongodb"
    REDIS = "redis"

@dataclass
class DatabaseConfig:
    """Database configuration"""
    db_type: DatabaseType
    host: str
    port: int
    database: str
    username: str
    password: str
    connection_string: str
    pool_size: int
    max_overflow: int
    timeout: int

@dataclass
class MedicalRecord:
    """Medical record structure"""
    record_id: str
    patient_id: str
    platform_source: str
    data_type: str
    data: Dict[str, Any]
    timestamp: datetime
    version: str
    checksum: str
    is_synced: bool
    created_at: datetime
    updated_at: datetime

class BaseDatabase:
    """Base database interface"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
        self.is_connected = False
        
    async def connect(self):
        """Connect to database"""
        raise NotImplementedError
    
    async def disconnect(self):
        """Disconnect from database"""
        raise NotImplementedError
    
    async def health_check(self) -> bool:
        """Check database health"""
        raise NotImplementedError
    
    async def create_tables(self):
        """Create database tables"""
        raise NotImplementedError
    
    async def insert_medical_record(self, record: MedicalRecord) -> bool:
        """Insert medical record"""
        raise NotImplementedError
    
    async def get_medical_records(self, patient_id: str = None, limit: int = 100) -> List[MedicalRecord]:
        """Get medical records"""
        raise NotImplementedError

class SQLiteDatabase(BaseDatabase):
    """SQLite database implementation"""
    
    def __init__(self, config: DatabaseConfig):
        super().__init__(config)
        self.db_path = config.connection_string.replace("sqlite:///", "")
        self.engine = None
        self.SessionLocal = None
        
    async def connect(self):
        """Connect to SQLite database"""
        try:
            # Create database directory if it doesn't exist
            db_dir = Path(self.db_path).parent
            db_dir.mkdir(parents=True, exist_ok=True)
            
            # Create engine
            self.engine = create_engine(
                self.config.connection_string,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool
            )
            
            # Create session factory
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            
            # Create tables
            await self.create_tables()
            
            self.is_connected = True
            logger.info(f"Connected to SQLite database: {self.db_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to SQLite database: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from SQLite database"""
        try:
            if self.engine:
                self.engine.dispose()
            self.is_connected = False
            logger.info("Disconnected from SQLite database")
        except Exception as e:
            logger.error(f"Error disconnecting from SQLite database: {e}")
    
    async def health_check(self) -> bool:
        """Check SQLite database health"""
        try:
            with self.SessionLocal() as session:
                session.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"SQLite health check failed: {e}")
            return False
    
    async def create_tables(self):
        """Create SQLite tables"""
        try:
            Base = declarative_base()
            
            class MedicalRecordTable(Base):
                __tablename__ = "medical_records"
                
                record_id = Column(String, primary_key=True)
                patient_id = Column(String, nullable=False)
                platform_source = Column(String, nullable=False)
                data_type = Column(String, nullable=False)
                data = Column(Text, nullable=False)  # JSON string
                timestamp = Column(DateTime, nullable=False)
                version = Column(String, nullable=False)
                checksum = Column(String, nullable=False)
                is_synced = Column(Boolean, default=False)
                created_at = Column(DateTime, default=datetime.utcnow)
                updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
            
            # Create tables
            Base.metadata.create_all(bind=self.engine)
            logger.info("SQLite tables created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create SQLite tables: {e}")
    
    async def insert_medical_record(self, record: MedicalRecord) -> bool:
        """Insert medical record into SQLite"""
        try:
            with self.SessionLocal() as session:
                record_dict = asdict(record)
                record_dict['data'] = json.dumps(record.data)
                
                # Create table row
                from sqlalchemy import text
                insert_query = text("""
                    INSERT INTO medical_records 
                    (record_id, patient_id, platform_source, data_type, data, timestamp, version, checksum, is_synced, created_at, updated_at)
                    VALUES (:record_id, :patient_id, :platform_source, :data_type, :data, :timestamp, :version, :checksum, :is_synced, :created_at, :updated_at)
                """)
                
                session.execute(insert_query, record_dict)
                session.commit()
                
                logger.info(f"Medical record inserted: {record.record_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to insert medical record: {e}")
            return False
    
    async def get_medical_records(self, patient_id: str = None, limit: int = 100) -> List[MedicalRecord]:
        """Get medical records from SQLite"""
        try:
            with self.SessionLocal() as session:
                from sqlalchemy import text
                
                if patient_id:
                    query = text("""
                        SELECT * FROM medical_records 
                        WHERE patient_id = :patient_id 
                        ORDER BY timestamp DESC 
                        LIMIT :limit
                    """)
                    result = session.execute(query, {"patient_id": patient_id, "limit": limit})
                else:
                    query = text("""
                        SELECT * FROM medical_records 
                        ORDER BY timestamp DESC 
                        LIMIT :limit
                    """)
                    result = session.execute(query, {"limit": limit})
                
                records = []
                for row in result:
                    record = MedicalRecord(
                        record_id=row.record_id,
                        patient_id=row.patient_id,
                        platform_source=row.platform_source,
                        data_type=row.data_type,
                        data=json.loads(row.data),
                        timestamp=row.timestamp,
                        version=row.version,
                        checksum=row.checksum,
                        is_synced=row.is_synced,
                        created_at=row.created_at,
                        updated_at=row.updated_at
                    )
                    records.append(record)
                
                return records
                
        except Exception as e:
            logger.error(f"Failed to get medical records: {e}")
            return []

class CrossPlatformDatabaseManager:
    """Manager for cross-platform database systems"""
    
    def __init__(self):
        self.databases = {}
        self.configs = self._load_database_configs()
        self._init_databases()
        
    def _load_database_configs(self) -> Dict[str, DatabaseConfig]:
        """Load database configurations for all platforms"""
        return {
            'linux': DatabaseConfig(
                db_type=DatabaseType.SQLITE,
                host='localhost',
                port=0,
                database='linux_medical',
                username='',
                password='',
                connection_string='sqlite:///databases/linux_medical.db',
                pool_size=10,
                max_overflow=20,
                timeout=30
            ),
            'windows': DatabaseConfig(
                db_type=DatabaseType.SQLITE,
                host='localhost',
                port=0,
                database='windows_medical',
                username='',
                password='',
                connection_string='sqlite:///databases/windows_medical.db',
                pool_size=10,
                max_overflow=20,
                timeout=30
            ),
            'macos': DatabaseConfig(
                db_type=DatabaseType.SQLITE,
                host='localhost',
                port=0,
                database='macos_medical',
                username='',
                password='',
                connection_string='sqlite:///databases/macos_medical.db',
                pool_size=10,
                max_overflow=20,
                timeout=30
            ),
            'web': DatabaseConfig(
                db_type=DatabaseType.SQLITE,
                host='localhost',
                port=0,
                database='web_medical',
                username='',
                password='',
                connection_string='sqlite:///databases/web_medical.db',
                pool_size=10,
                max_overflow=20,
                timeout=30
            )
        }
    
    def _init_databases(self):
        """Initialize database instances for all platforms"""
        for platform, config in self.configs.items():
            if config.db_type == DatabaseType.SQLITE:
                self.databases[platform] = SQLiteDatabase(config)
    
    async def connect_all_databases(self):
        """Connect to all databases"""
        for platform, database in self.databases.items():
            try:
                await database.connect()
                logger.info(f"Connected to {platform} database")
            except Exception as e:
                logger.error(f"Failed to connect to {platform} database: {e}")
    
    async def disconnect_all_databases(self):
        """Disconnect from all databases"""
        for platform, database in self.databases.items():
            try:
                await database.disconnect()
                logger.info(f"Disconnected from {platform} database")
            except Exception as e:
                logger.error(f"Failed to disconnect from {platform} database: {e}")
    
    def get_database(self, platform: str) -> BaseDatabase:
        """Get database for specific platform"""
        return self.databases.get(platform)
    
    async def health_check_all(self) -> Dict[str, bool]:
        """Health check all databases"""
        results = {}
        for platform, database in self.databases.items():
            try:
                results[platform] = await database.health_check()
            except Exception as e:
                logger.error(f"Health check failed for {platform}: {e}")
                results[platform] = False
        return results
    
    async def sync_data_across_platforms(self, record: MedicalRecord):
        """Sync data across all platforms"""
        for platform, database in self.databases.items():
            if platform != record.platform_source:
                try:
                    await database.insert_medical_record(record)
                    logger.info(f"Data synced to {platform}")
                except Exception as e:
                    logger.error(f"Failed to sync data to {platform}: {e}")

def get_database_manager() -> CrossPlatformDatabaseManager:
    """Get database manager instance"""
    return CrossPlatformDatabaseManager()

def init_database_manager() -> CrossPlatformDatabaseManager:
    """Initialize database manager"""
    return CrossPlatformDatabaseManager()

if __name__ == "__main__":
    # Initialize and test database manager
    async def main():
        manager = init_database_manager()
        
        # Connect to all databases
        await manager.connect_all_databases()
        
        # Health check
        health_results = await manager.health_check_all()
        print("Database Health Check Results:", health_results)
        
        # Test medical record
        test_record = MedicalRecord(
            record_id="test_001",
            patient_id="patient_001",
            platform_source="test",
            data_type="blood_analysis",
            data={"hemoglobin": 14, "wbc": 7000},
            timestamp=datetime.utcnow(),
            version="1.0.0",
            checksum="test_checksum",
            is_synced=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Insert test record
        for platform, database in manager.databases.items():
            success = await database.insert_medical_record(test_record)
            print(f"Insert to {platform}: {'Success' if success else 'Failed'}")
        
        # Disconnect from all databases
        await manager.disconnect_all_databases()
    
    asyncio.run(main()) 