#!/usr/bin/env python3
"""
Database Integration System for Medical AI
نظام تكامل قاعدة البيانات للذكاء الاصطناعي الطبي
"""

import sqlite3
import psycopg2
import psycopg2.extras
import json
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from pathlib import Path
import threading

class DatabaseManager:
    """Unified database manager supporting SQLite and PostgreSQL"""
    
    def __init__(self, db_type: str = 'sqlite', connection_string: str = None):
        self.db_type = db_type.lower()
        self.connection_string = connection_string
        self.connection = None
        self.cursor = None
        self.lock = threading.Lock()
        self.logger = logging.getLogger('database')
        
        # Default connection strings
        if not connection_string:
            if self.db_type == 'sqlite':
                self.connection_string = 'medical_ai.db'
            elif self.db_type == 'postgresql':
                self.connection_string = 'postgresql://postgres:password@localhost:5432/medical_ai'
    
    def connect(self) -> bool:
        """Connect to database"""
        try:
            with self.lock:
                if self.db_type == 'sqlite':
                    self.connection = sqlite3.connect(
                        self.connection_string,
                        check_same_thread=False
                    )
                    self.connection.row_factory = sqlite3.Row
                    self.cursor = self.connection.cursor()
                    
                elif self.db_type == 'postgresql':
                    self.connection = psycopg2.connect(
                        self.connection_string,
                        cursor_factory=psycopg2.extras.RealDictCursor
                    )
                    self.cursor = self.connection.cursor()
                
                self.logger.info(f"Connected to {self.db_type} database")
                return True
                
        except Exception as e:
            self.logger.error(f"Database connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from database"""
        try:
            with self.lock:
                if self.cursor:
                    self.cursor.close()
                if self.connection:
                    self.connection.close()
                self.logger.info("Disconnected from database")
        except Exception as e:
            self.logger.error(f"Database disconnection error: {e}")
    
    def create_tables(self):
        """Create all necessary tables"""
        try:
            if self.db_type == 'sqlite':
                self._create_sqlite_tables()
            elif self.db_type == 'postgresql':
                self._create_postgresql_tables()
            
            self.logger.info("Database tables created successfully")
            
        except Exception as e:
            self.logger.error(f"Table creation failed: {e}")
            raise
    
    def _create_sqlite_tables(self):
        """Create SQLite tables"""
        tables = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT UNIQUE NOT NULL,
                user_id INTEGER REFERENCES users(id),
                age INTEGER NOT NULL,
                gender INTEGER NOT NULL,
                glucose REAL NOT NULL,
                bmi REAL NOT NULL,
                blood_pressure REAL NOT NULL,
                smoking INTEGER NOT NULL,
                family_history INTEGER NOT NULL,
                exercise_frequency INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER REFERENCES patients(id),
                model_name TEXT NOT NULL,
                features TEXT NOT NULL,
                prediction REAL NOT NULL,
                probability REAL NOT NULL,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS model_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_name TEXT NOT NULL,
                accuracy REAL NOT NULL,
                precision REAL NOT NULL,
                recall REAL NOT NULL,
                f1_score REAL NOT NULL,
                training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS system_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                module TEXT,
                user_id INTEGER REFERENCES users(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS api_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                method TEXT NOT NULL,
                endpoint TEXT NOT NULL,
                status_code INTEGER NOT NULL,
                response_time REAL NOT NULL,
                user_id INTEGER REFERENCES users(id),
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        for table_sql in tables:
            self.cursor.execute(table_sql)
        
        self.connection.commit()
    
    def _create_postgresql_tables(self):
        """Create PostgreSQL tables"""
        tables = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                name VARCHAR(255) NOT NULL,
                role VARCHAR(50) DEFAULT 'user',
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS patients (
                id SERIAL PRIMARY KEY,
                patient_id VARCHAR(50) UNIQUE NOT NULL,
                user_id INTEGER REFERENCES users(id),
                age INTEGER NOT NULL,
                gender INTEGER NOT NULL,
                glucose REAL NOT NULL,
                bmi REAL NOT NULL,
                blood_pressure REAL NOT NULL,
                smoking INTEGER NOT NULL,
                family_history INTEGER NOT NULL,
                exercise_frequency INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                model_name VARCHAR(100) NOT NULL,
                features JSONB NOT NULL,
                prediction REAL NOT NULL,
                probability REAL NOT NULL,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS model_performance (
                id SERIAL PRIMARY KEY,
                model_name VARCHAR(100) NOT NULL,
                accuracy REAL NOT NULL,
                precision REAL NOT NULL,
                recall REAL NOT NULL,
                f1_score REAL NOT NULL,
                training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS system_logs (
                id SERIAL PRIMARY KEY,
                level VARCHAR(20) NOT NULL,
                message TEXT NOT NULL,
                module VARCHAR(100),
                user_id INTEGER REFERENCES users(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS api_requests (
                id SERIAL PRIMARY KEY,
                method VARCHAR(10) NOT NULL,
                endpoint VARCHAR(255) NOT NULL,
                status_code INTEGER NOT NULL,
                response_time REAL NOT NULL,
                user_id INTEGER REFERENCES users(id),
                ip_address INET,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        for table_sql in tables:
            self.cursor.execute(table_sql)
        
        self.connection.commit()
    
    def insert_user(self, email: str, password_hash: str, name: str, 
                   role: str = 'user') -> Optional[int]:
        """Insert new user"""
        try:
            with self.lock:
                if self.db_type == 'sqlite':
                    self.cursor.execute(
                        "INSERT INTO users (email, password_hash, name, role) VALUES (?, ?, ?, ?)",
                        (email, password_hash, name, role)
                    )
                else:
                    self.cursor.execute(
                        "INSERT INTO users (email, password_hash, name, role) VALUES (%s, %s, %s, %s) RETURNING id",
                        (email, password_hash, name, role)
                    )
                
                self.connection.commit()
                
                if self.db_type == 'sqlite':
                    return self.cursor.lastrowid
                else:
                    return self.cursor.fetchone()['id']
                    
        except Exception as e:
            self.logger.error(f"User insertion failed: {e}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        try:
            with self.lock:
                if self.db_type == 'sqlite':
                    self.cursor.execute(
                        "SELECT * FROM users WHERE email = ?",
                        (email,)
                    )
                    row = self.cursor.fetchone()
                    if row:
                        return dict(row)
                else:
                    self.cursor.execute(
                        "SELECT * FROM users WHERE email = %s",
                        (email,)
                    )
                    row = self.cursor.fetchone()
                    if row:
                        return dict(row)
                
                return None
                
        except Exception as e:
            self.logger.error(f"User retrieval failed: {e}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        try:
            with self.lock:
                if self.db_type == 'sqlite':
                    self.cursor.execute(
                        "SELECT * FROM users WHERE id = ?",
                        (user_id,)
                    )
                    row = self.cursor.fetchone()
                    if row:
                        return dict(row)
                else:
                    self.cursor.execute(
                        "SELECT * FROM users WHERE id = %s",
                        (user_id,)
                    )
                    row = self.cursor.fetchone()
                    if row:
                        return dict(row)
                
                return None
                
        except Exception as e:
            self.logger.error(f"User retrieval failed: {e}")
            return None
    
    def insert_patient(self, patient_id: str, user_id: int, age: int, 
                      gender: int, glucose: float, bmi: float, 
                      blood_pressure: float, smoking: int, 
                      family_history: int, exercise_frequency: int) -> Optional[int]:
        """Insert new patient"""
        try:
            with self.lock:
                if self.db_type == 'sqlite':
                    self.cursor.execute(
                        """INSERT INTO patients (patient_id, user_id, age, gender, 
                        glucose, bmi, blood_pressure, smoking, family_history, 
                        exercise_frequency) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (patient_id, user_id, age, gender, glucose, bmi, 
                         blood_pressure, smoking, family_history, exercise_frequency)
                    )
                else:
                    self.cursor.execute(
                        """INSERT INTO patients (patient_id, user_id, age, gender, 
                        glucose, bmi, blood_pressure, smoking, family_history, 
                        exercise_frequency) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) 
                        RETURNING id""",
                        (patient_id, user_id, age, gender, glucose, bmi, 
                         blood_pressure, smoking, family_history, exercise_frequency)
                    )
                
                self.connection.commit()
                
                if self.db_type == 'sqlite':
                    return self.cursor.lastrowid
                else:
                    return self.cursor.fetchone()['id']
                    
        except Exception as e:
            self.logger.error(f"Patient insertion failed: {e}")
            return None
    
    def insert_prediction(self, patient_id: int, model_name: str, 
                         features: Dict[str, Any], prediction: float, 
                         probability: float, confidence: float = None) -> Optional[int]:
        """Insert prediction result"""
        try:
            with self.lock:
                features_json = json.dumps(features)
                
                if self.db_type == 'sqlite':
                    self.cursor.execute(
                        """INSERT INTO predictions (patient_id, model_name, features, 
                        prediction, probability, confidence) VALUES (?, ?, ?, ?, ?, ?)""",
                        (patient_id, model_name, features_json, prediction, 
                         probability, confidence)
                    )
                else:
                    self.cursor.execute(
                        """INSERT INTO predictions (patient_id, model_name, features, 
                        prediction, probability, confidence) VALUES (%s, %s, %s, %s, %s, %s) 
                        RETURNING id""",
                        (patient_id, model_name, features_json, prediction, 
                         probability, confidence)
                    )
                
                self.connection.commit()
                
                if self.db_type == 'sqlite':
                    return self.cursor.lastrowid
                else:
                    return self.cursor.fetchone()['id']
                    
        except Exception as e:
            self.logger.error(f"Prediction insertion failed: {e}")
            return None
    
    def get_predictions_by_patient(self, patient_id: int) -> List[Dict[str, Any]]:
        """Get predictions for a patient"""
        try:
            with self.lock:
                if self.db_type == 'sqlite':
                    self.cursor.execute(
                        "SELECT * FROM predictions WHERE patient_id = ? ORDER BY created_at DESC",
                        (patient_id,)
                    )
                    rows = self.cursor.fetchall()
                    return [dict(row) for row in rows]
                else:
                    self.cursor.execute(
                        "SELECT * FROM predictions WHERE patient_id = %s ORDER BY created_at DESC",
                        (patient_id,)
                    )
                    rows = self.cursor.fetchall()
                    return [dict(row) for row in rows]
                    
        except Exception as e:
            self.logger.error(f"Predictions retrieval failed: {e}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            with self.lock:
                stats = {}
                
                # Count users
                if self.db_type == 'sqlite':
                    self.cursor.execute("SELECT COUNT(*) FROM users")
                    stats['total_users'] = self.cursor.fetchone()[0]
                    
                    self.cursor.execute("SELECT COUNT(*) FROM patients")
                    stats['total_patients'] = self.cursor.fetchone()[0]
                    
                    self.cursor.execute("SELECT COUNT(*) FROM predictions")
                    stats['total_predictions'] = self.cursor.fetchone()[0]
                else:
                    self.cursor.execute("SELECT COUNT(*) FROM users")
                    stats['total_users'] = self.cursor.fetchone()['count']
                    
                    self.cursor.execute("SELECT COUNT(*) FROM patients")
                    stats['total_patients'] = self.cursor.fetchone()['count']
                    
                    self.cursor.execute("SELECT COUNT(*) FROM predictions")
                    stats['total_predictions'] = self.cursor.fetchone()['count']
                
                return stats
                
        except Exception as e:
            self.logger.error(f"Statistics retrieval failed: {e}")
            return {}
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute custom query"""
        try:
            with self.lock:
                if params:
                    self.cursor.execute(query, params)
                else:
                    self.cursor.execute(query)
                
                if self.db_type == 'sqlite':
                    rows = self.cursor.fetchall()
                    return [dict(row) for row in rows]
                else:
                    rows = self.cursor.fetchall()
                    return [dict(row) for row in rows]
                    
        except Exception as e:
            self.logger.error(f"Query execution failed: {e}")
            return []
    
    def backup_database(self, backup_path: str) -> bool:
        """Backup database"""
        try:
            if self.db_type == 'sqlite':
                import shutil
                shutil.copy2(self.connection_string, backup_path)
                return True
            else:
                # PostgreSQL backup would require pg_dump
                self.logger.warning("PostgreSQL backup not implemented")
                return False
                
        except Exception as e:
            self.logger.error(f"Database backup failed: {e}")
            return False
    
    def restore_database(self, backup_path: str) -> bool:
        """Restore database from backup"""
        try:
            if self.db_type == 'sqlite':
                import shutil
                shutil.copy2(backup_path, self.connection_string)
                return True
            else:
                # PostgreSQL restore would require pg_restore
                self.logger.warning("PostgreSQL restore not implemented")
                return False
                
        except Exception as e:
            self.logger.error(f"Database restore failed: {e}")
            return False

# Global database manager instance
db_manager = None

def get_database_manager(db_type: str = 'sqlite', connection_string: str = None) -> DatabaseManager:
    """Get global database manager instance"""
    global db_manager
    if db_manager is None:
        db_manager = DatabaseManager(db_type, connection_string)
    return db_manager

def init_database(db_type: str = 'sqlite', connection_string: str = None) -> DatabaseManager:
    """Initialize database connection and create tables"""
    manager = get_database_manager(db_type, connection_string)
    
    if manager.connect():
        manager.create_tables()
        return manager
    else:
        raise Exception("Failed to connect to database")
