#!/usr/bin/env python3
"""
Advanced Database Integration for Medical AI System
Supports chatmcp-main, mcp-agent-main, and s-qal components
"""

import sqlite3
import psycopg2
import json
import uuid
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import asyncio
import asyncpg
from contextlib import asynccontextmanager

from advanced_integration_config import get_advanced_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedDatabaseManager:
    """Advanced database manager supporting all integrated components"""
    
    def __init__(self, db_type: str = 'sqlite', db_url: str = None):
        self.config = get_advanced_config()
        self.db_type = db_type
        self.db_url = db_url or self._get_default_url()
        self.connection = None
        self.async_pool = None
        
        # Initialize database
        self._init_database()
    
    def _get_default_url(self) -> str:
        """Get default database URL based on type"""
        if self.db_type == 'postgresql':
            return f"postgresql://{self.config.database_schema.user}:{self.config.database_schema.password}@{self.config.database_schema.host}:{self.config.database_schema.port}/{self.config.database_schema.name}"
        else:
            return 'advanced_medical_ai.db'
    
    def _init_database(self):
        """Initialize database and create tables"""
        try:
            if self.db_type == 'postgresql':
                self._init_postgresql()
            else:
                self._init_sqlite()
            
            self._create_tables()
            logger.info(f"Database initialized successfully: {self.db_url}")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    def _init_postgresql(self):
        """Initialize PostgreSQL connection"""
        try:
            self.connection = psycopg2.connect(self.db_url)
            self.connection.autocommit = True
        except Exception as e:
            logger.error(f"PostgreSQL connection failed: {e}")
            raise
    
    def _init_sqlite(self):
        """Initialize SQLite connection"""
        try:
            self.connection = sqlite3.connect(self.db_url)
            self.connection.row_factory = sqlite3.Row
        except Exception as e:
            logger.error(f"SQLite connection failed: {e}")
            raise
    
    async def _init_async_pool(self):
        """Initialize async connection pool for PostgreSQL"""
        if self.db_type == 'postgresql':
            try:
                self.async_pool = await asyncpg.create_pool(self.db_url)
            except Exception as e:
                logger.error(f"Async PostgreSQL pool creation failed: {e}")
                raise
    
    def _create_tables(self):
        """Create all necessary tables"""
        tables = [
            self._create_patients_table(),
            self._create_ai_diagnosis_logs_table(),
            self._create_chat_history_table(),
            self._create_agent_actions_table(),
            self._create_sensor_data_table(),
            self._create_test_data_table(),
            self._create_model_performance_table(),
            self._create_users_table(),
            self._create_sessions_table(),
            self._create_appointments_table(),
            self._create_prescriptions_table(),
            self._create_lab_results_table(),
            self._create_medical_images_table(),
            self._create_emergency_alerts_table(),
            self._create_audit_logs_table()
        ]
        
        cursor = self.connection.cursor()
        for table_sql in tables:
            try:
                cursor.execute(table_sql)
                logger.info("Table created successfully")
            except Exception as e:
                logger.warning(f"Table creation warning: {e}")
        
        self.connection.commit()
    
    def _create_patients_table(self) -> str:
        """Create patients table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS patients (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                name VARCHAR(255) NOT NULL,
                age INTEGER,
                gender VARCHAR(10),
                phone VARCHAR(20),
                email VARCHAR(255),
                address TEXT,
                blood_type VARCHAR(5),
                emergency_contact VARCHAR(255),
                medical_history JSONB,
                allergies JSONB,
                medications JSONB,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS patients (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                blood_type TEXT,
                emergency_contact TEXT,
                medical_history TEXT,
                allergies TEXT,
                medications TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_ai_diagnosis_logs_table(self) -> str:
        """Create AI diagnosis logs table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS ai_diagnosis_logs (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                model_used VARCHAR(100),
                input_data JSONB,
                prediction JSONB,
                confidence_score DECIMAL(5,4),
                diagnosis TEXT,
                recommendations JSONB,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS ai_diagnosis_logs (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                model_used TEXT,
                input_data TEXT,
                prediction TEXT,
                confidence_score REAL,
                diagnosis TEXT,
                recommendations TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_chat_history_table(self) -> str:
        """Create chat history table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS chat_history (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                agent_id UUID,
                session_id UUID,
                message_type VARCHAR(20),
                message_content TEXT,
                message_metadata JSONB,
                timestamp TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS chat_history (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                agent_id TEXT,
                session_id TEXT,
                message_type TEXT,
                message_content TEXT,
                message_metadata TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_agent_actions_table(self) -> str:
        """Create agent actions table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS agent_actions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                agent_id UUID,
                agent_type VARCHAR(50),
                patient_id UUID REFERENCES patients(id),
                action_type VARCHAR(100),
                action_data JSONB,
                status VARCHAR(20),
                created_at TIMESTAMP DEFAULT NOW(),
                completed_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS agent_actions (
                id TEXT PRIMARY KEY,
                agent_id TEXT,
                agent_type TEXT,
                patient_id TEXT REFERENCES patients(id),
                action_type TEXT,
                action_data TEXT,
                status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            );
            """
    
    def _create_sensor_data_table(self) -> str:
        """Create sensor data table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS sensor_data (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                sensor_type VARCHAR(50),
                value DECIMAL(10,4),
                unit VARCHAR(20),
                timestamp TIMESTAMP DEFAULT NOW(),
                metadata JSONB
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS sensor_data (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                sensor_type TEXT,
                value REAL,
                unit TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT
            );
            """
    
    def _create_test_data_table(self) -> str:
        """Create test data table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS test_data (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                test_type VARCHAR(100),
                test_result JSONB,
                test_images JSONB,
                lab_notes TEXT,
                doctor_notes TEXT,
                status VARCHAR(20),
                created_at TIMESTAMP DEFAULT NOW(),
                completed_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS test_data (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                test_type TEXT,
                test_result TEXT,
                test_images TEXT,
                lab_notes TEXT,
                doctor_notes TEXT,
                status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            );
            """
    
    def _create_model_performance_table(self) -> str:
        """Create model performance table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS model_performance (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                model_name VARCHAR(100),
                model_version VARCHAR(20),
                accuracy DECIMAL(5,4),
                precision DECIMAL(5,4),
                recall DECIMAL(5,4),
                f1_score DECIMAL(5,4),
                test_date TIMESTAMP DEFAULT NOW(),
                test_data_size INTEGER,
                performance_metrics JSONB
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS model_performance (
                id TEXT PRIMARY KEY,
                model_name TEXT,
                model_version TEXT,
                accuracy REAL,
                precision REAL,
                recall REAL,
                f1_score REAL,
                test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                test_data_size INTEGER,
                performance_metrics TEXT
            );
            """
    
    def _create_users_table(self) -> str:
        """Create users table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS users (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                name VARCHAR(255),
                role VARCHAR(50) DEFAULT 'user',
                is_active BOOLEAN DEFAULT TRUE,
                two_factor_enabled BOOLEAN DEFAULT FALSE,
                two_factor_secret VARCHAR(255),
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT,
                role TEXT DEFAULT 'user',
                is_active INTEGER DEFAULT 1,
                two_factor_enabled INTEGER DEFAULT 0,
                two_factor_secret TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_sessions_table(self) -> str:
        """Create sessions table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS sessions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(id),
                session_token VARCHAR(255) UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT REFERENCES users(id),
                session_token TEXT UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_appointments_table(self) -> str:
        """Create appointments table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS appointments (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                doctor_id UUID REFERENCES users(id),
                appointment_date TIMESTAMP NOT NULL,
                duration_minutes INTEGER DEFAULT 30,
                status VARCHAR(20) DEFAULT 'scheduled',
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS appointments (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                doctor_id TEXT REFERENCES users(id),
                appointment_date TIMESTAMP NOT NULL,
                duration_minutes INTEGER DEFAULT 30,
                status TEXT DEFAULT 'scheduled',
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_prescriptions_table(self) -> str:
        """Create prescriptions table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS prescriptions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                doctor_id UUID REFERENCES users(id),
                medications JSONB,
                dosage_instructions TEXT,
                duration_days INTEGER,
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT NOW(),
                expires_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS prescriptions (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                doctor_id TEXT REFERENCES users(id),
                medications TEXT,
                dosage_instructions TEXT,
                duration_days INTEGER,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP
            );
            """
    
    def _create_lab_results_table(self) -> str:
        """Create lab results table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS lab_results (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                test_name VARCHAR(100),
                test_values JSONB,
                reference_ranges JSONB,
                interpretation TEXT,
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT NOW(),
                completed_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS lab_results (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                test_name TEXT,
                test_values TEXT,
                reference_ranges TEXT,
                interpretation TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            );
            """
    
    def _create_medical_images_table(self) -> str:
        """Create medical images table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS medical_images (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                image_type VARCHAR(50),
                image_path VARCHAR(500),
                image_metadata JSONB,
                ai_analysis JSONB,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS medical_images (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                image_type TEXT,
                image_path TEXT,
                image_metadata TEXT,
                ai_analysis TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_emergency_alerts_table(self) -> str:
        """Create emergency alerts table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS emergency_alerts (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                patient_id UUID REFERENCES patients(id),
                alert_type VARCHAR(50),
                severity VARCHAR(20),
                message TEXT,
                sensor_data JSONB,
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT NOW(),
                resolved_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS emergency_alerts (
                id TEXT PRIMARY KEY,
                patient_id TEXT REFERENCES patients(id),
                alert_type TEXT,
                severity TEXT,
                message TEXT,
                sensor_data TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP
            );
            """
    
    def _create_audit_logs_table(self) -> str:
        """Create audit logs table"""
        if self.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS audit_logs (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(id),
                action VARCHAR(100),
                resource_type VARCHAR(50),
                resource_id UUID,
                details JSONB,
                ip_address INET,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS audit_logs (
                id TEXT PRIMARY KEY,
                user_id TEXT REFERENCES users(id),
                action TEXT,
                resource_type TEXT,
                resource_id TEXT,
                details TEXT,
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _generate_id(self) -> str:
        """Generate UUID for database records"""
        return str(uuid.uuid4())
    
    def _serialize_json(self, data: Any) -> str:
        """Serialize data to JSON string"""
        if self.db_type == 'postgresql':
            return json.dumps(data) if data else None
        else:
            return json.dumps(data) if data else None
    
    def _deserialize_json(self, data: str) -> Any:
        """Deserialize JSON string to data"""
        if data:
            try:
                return json.loads(data)
            except:
                return data
        return None
    
    # Patient Management Methods
    def create_patient(self, patient_data: Dict[str, Any]) -> str:
        """Create a new patient record"""
        patient_id = self._generate_id()
        
        query = """
        INSERT INTO patients (id, name, age, gender, phone, email, address, blood_type, 
                             emergency_contact, medical_history, allergies, medications)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            patient_id,
            patient_data.get('name'),
            patient_data.get('age'),
            patient_data.get('gender'),
            patient_data.get('phone'),
            patient_data.get('email'),
            patient_data.get('address'),
            patient_data.get('blood_type'),
            patient_data.get('emergency_contact'),
            self._serialize_json(patient_data.get('medical_history')),
            self._serialize_json(patient_data.get('allergies')),
            self._serialize_json(patient_data.get('medications'))
        ))
        
        self.connection.commit()
        logger.info(f"Patient created with ID: {patient_id}")
        return patient_id
    
    def get_patient(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Get patient by ID"""
        query = "SELECT * FROM patients WHERE id = ?"
        cursor = self.connection.cursor()
        cursor.execute(query, (patient_id,))
        row = cursor.fetchone()
        
        if row:
            patient = dict(row)
            # Deserialize JSON fields
            for field in ['medical_history', 'allergies', 'medications']:
                patient[field] = self._deserialize_json(patient[field])
            return patient
        return None
    
    def update_patient(self, patient_id: str, patient_data: Dict[str, Any]) -> bool:
        """Update patient record"""
        query = """
        UPDATE patients SET name=?, age=?, gender=?, phone=?, email=?, address=?, 
                           blood_type=?, emergency_contact=?, medical_history=?, 
                           allergies=?, medications=?, updated_at=NOW()
        WHERE id=?
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            patient_data.get('name'),
            patient_data.get('age'),
            patient_data.get('gender'),
            patient_data.get('phone'),
            patient_data.get('email'),
            patient_data.get('address'),
            patient_data.get('blood_type'),
            patient_data.get('emergency_contact'),
            self._serialize_json(patient_data.get('medical_history')),
            self._serialize_json(patient_data.get('allergies')),
            self._serialize_json(patient_data.get('medications')),
            patient_id
        ))
        
        self.connection.commit()
        return cursor.rowcount > 0
    
    def list_patients(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """List all patients with pagination"""
        query = "SELECT * FROM patients ORDER BY created_at DESC LIMIT ? OFFSET ?"
        cursor = self.connection.cursor()
        cursor.execute(query, (limit, offset))
        rows = cursor.fetchall()
        
        patients = []
        for row in rows:
            patient = dict(row)
            # Deserialize JSON fields
            for field in ['medical_history', 'allergies', 'medications']:
                patient[field] = self._deserialize_json(patient[field])
            patients.append(patient)
        
        return patients
    
    # AI Diagnosis Logs Methods
    def log_ai_diagnosis(self, diagnosis_data: Dict[str, Any]) -> str:
        """Log AI diagnosis"""
        diagnosis_id = self._generate_id()
        
        query = """
        INSERT INTO ai_diagnosis_logs (id, patient_id, model_used, input_data, 
                                      prediction, confidence_score, diagnosis, recommendations)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            diagnosis_id,
            diagnosis_data.get('patient_id'),
            diagnosis_data.get('model_used'),
            self._serialize_json(diagnosis_data.get('input_data')),
            self._serialize_json(diagnosis_data.get('prediction')),
            diagnosis_data.get('confidence_score'),
            diagnosis_data.get('diagnosis'),
            self._serialize_json(diagnosis_data.get('recommendations'))
        ))
        
        self.connection.commit()
        logger.info(f"AI diagnosis logged with ID: {diagnosis_id}")
        return diagnosis_id
    
    def get_ai_diagnosis_history(self, patient_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get AI diagnosis history for a patient"""
        query = """
        SELECT * FROM ai_diagnosis_logs 
        WHERE patient_id = ? 
        ORDER BY created_at DESC 
        LIMIT ?
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (patient_id, limit))
        rows = cursor.fetchall()
        
        diagnoses = []
        for row in rows:
            diagnosis = dict(row)
            # Deserialize JSON fields
            for field in ['input_data', 'prediction', 'recommendations']:
                diagnosis[field] = self._deserialize_json(diagnosis[field])
            diagnoses.append(diagnosis)
        
        return diagnoses
    
    # Chat History Methods
    def add_chat_message(self, chat_data: Dict[str, Any]) -> str:
        """Add a chat message"""
        message_id = self._generate_id()
        
        query = """
        INSERT INTO chat_history (id, patient_id, agent_id, session_id, 
                                 message_type, message_content, message_metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            message_id,
            chat_data.get('patient_id'),
            chat_data.get('agent_id'),
            chat_data.get('session_id'),
            chat_data.get('message_type'),
            chat_data.get('message_content'),
            self._serialize_json(chat_data.get('message_metadata'))
        ))
        
        self.connection.commit()
        return message_id
    
    def get_chat_history(self, patient_id: str, session_id: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get chat history for a patient"""
        if session_id:
            query = """
            SELECT * FROM chat_history 
            WHERE patient_id = ? AND session_id = ?
            ORDER BY timestamp ASC 
            LIMIT ?
            """
            params = (patient_id, session_id, limit)
        else:
            query = """
            SELECT * FROM chat_history 
            WHERE patient_id = ?
            ORDER BY timestamp DESC 
            LIMIT ?
            """
            params = (patient_id, limit)
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        messages = []
        for row in rows:
            message = dict(row)
            message['message_metadata'] = self._deserialize_json(message['message_metadata'])
            messages.append(message)
        
        return messages
    
    # Agent Actions Methods
    def log_agent_action(self, action_data: Dict[str, Any]) -> str:
        """Log agent action"""
        action_id = self._generate_id()
        
        query = """
        INSERT INTO agent_actions (id, agent_id, agent_type, patient_id, 
                                  action_type, action_data, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            action_id,
            action_data.get('agent_id'),
            action_data.get('agent_type'),
            action_data.get('patient_id'),
            action_data.get('action_type'),
            self._serialize_json(action_data.get('action_data')),
            action_data.get('status', 'pending')
        ))
        
        self.connection.commit()
        return action_id
    
    def update_agent_action_status(self, action_id: str, status: str, completed_at: datetime = None) -> bool:
        """Update agent action status"""
        if completed_at is None:
            completed_at = datetime.now()
        
        query = """
        UPDATE agent_actions 
        SET status = ?, completed_at = ?
        WHERE id = ?
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (status, completed_at, action_id))
        self.connection.commit()
        return cursor.rowcount > 0
    
    def get_agent_actions(self, patient_id: str = None, agent_type: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get agent actions with filters"""
        conditions = []
        params = []
        
        if patient_id:
            conditions.append("patient_id = ?")
            params.append(patient_id)
        
        if agent_type:
            conditions.append("agent_type = ?")
            params.append(agent_type)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        params.append(limit)
        
        query = f"""
        SELECT * FROM agent_actions 
        WHERE {where_clause}
        ORDER BY created_at DESC 
        LIMIT ?
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        actions = []
        for row in rows:
            action = dict(row)
            action['action_data'] = self._deserialize_json(action['action_data'])
            actions.append(action)
        
        return actions
    
    # Sensor Data Methods
    def add_sensor_data(self, sensor_data: Dict[str, Any]) -> str:
        """Add sensor data"""
        data_id = self._generate_id()
        
        query = """
        INSERT INTO sensor_data (id, patient_id, sensor_type, value, unit, metadata)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            data_id,
            sensor_data.get('patient_id'),
            sensor_data.get('sensor_type'),
            sensor_data.get('value'),
            sensor_data.get('unit'),
            self._serialize_json(sensor_data.get('metadata'))
        ))
        
        self.connection.commit()
        return data_id
    
    def get_sensor_data(self, patient_id: str, sensor_type: str = None, 
                       start_time: datetime = None, end_time: datetime = None, 
                       limit: int = 1000) -> List[Dict[str, Any]]:
        """Get sensor data with filters"""
        conditions = ["patient_id = ?"]
        params = [patient_id]
        
        if sensor_type:
            conditions.append("sensor_type = ?")
            params.append(sensor_type)
        
        if start_time:
            conditions.append("timestamp >= ?")
            params.append(start_time)
        
        if end_time:
            conditions.append("timestamp <= ?")
            params.append(end_time)
        
        where_clause = " AND ".join(conditions)
        params.append(limit)
        
        query = f"""
        SELECT * FROM sensor_data 
        WHERE {where_clause}
        ORDER BY timestamp DESC 
        LIMIT ?
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        data_points = []
        for row in rows:
            data_point = dict(row)
            data_point['metadata'] = self._deserialize_json(data_point['metadata'])
            data_points.append(data_point)
        
        return data_points
    
    # Test Data Methods
    def add_test_data(self, test_data: Dict[str, Any]) -> str:
        """Add test data"""
        test_id = self._generate_id()
        
        query = """
        INSERT INTO test_data (id, patient_id, test_type, test_result, test_images, 
                              lab_notes, doctor_notes, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            test_id,
            test_data.get('patient_id'),
            test_data.get('test_type'),
            self._serialize_json(test_data.get('test_result')),
            self._serialize_json(test_data.get('test_images')),
            test_data.get('lab_notes'),
            test_data.get('doctor_notes'),
            test_data.get('status', 'pending')
        ))
        
        self.connection.commit()
        return test_id
    
    def get_test_data(self, patient_id: str, test_type: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get test data with filters"""
        conditions = ["patient_id = ?"]
        params = [patient_id]
        
        if test_type:
            conditions.append("test_type = ?")
            params.append(test_type)
        
        where_clause = " AND ".join(conditions)
        params.append(limit)
        
        query = f"""
        SELECT * FROM test_data 
        WHERE {where_clause}
        ORDER BY created_at DESC 
        LIMIT ?
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        tests = []
        for row in rows:
            test = dict(row)
            test['test_result'] = self._deserialize_json(test['test_result'])
            test['test_images'] = self._deserialize_json(test['test_images'])
            tests.append(test)
        
        return tests
    
    # Model Performance Methods
    def log_model_performance(self, performance_data: Dict[str, Any]) -> str:
        """Log model performance metrics"""
        performance_id = self._generate_id()
        
        query = """
        INSERT INTO model_performance (id, model_name, model_version, accuracy, 
                                      precision, recall, f1_score, test_data_size, performance_metrics)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, (
            performance_id,
            performance_data.get('model_name'),
            performance_data.get('model_version'),
            performance_data.get('accuracy'),
            performance_data.get('precision'),
            performance_data.get('recall'),
            performance_data.get('f1_score'),
            performance_data.get('test_data_size'),
            self._serialize_json(performance_data.get('performance_metrics'))
        ))
        
        self.connection.commit()
        return performance_id
    
    def get_model_performance(self, model_name: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get model performance history"""
        if model_name:
            query = """
            SELECT * FROM model_performance 
            WHERE model_name = ?
            ORDER BY test_date DESC 
            LIMIT ?
            """
            params = (model_name, limit)
        else:
            query = """
            SELECT * FROM model_performance 
            ORDER BY test_date DESC 
            LIMIT ?
            """
            params = (limit,)
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        performances = []
        for row in rows:
            performance = dict(row)
            performance['performance_metrics'] = self._deserialize_json(performance['performance_metrics'])
            performances.append(performance)
        
        return performances
    
    # Utility Methods
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {}
        
        tables = [
            'patients', 'ai_diagnosis_logs', 'chat_history', 'agent_actions',
            'sensor_data', 'test_data', 'model_performance', 'users'
        ]
        
        cursor = self.connection.cursor()
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                stats[table] = count
            except Exception as e:
                logger.warning(f"Could not get count for table {table}: {e}")
                stats[table] = 0
        
        return stats
    
    def backup_database(self, backup_path: str) -> bool:
        """Backup database"""
        try:
            if self.db_type == 'sqlite':
                import shutil
                shutil.copy2(self.db_url, backup_path)
            else:
                # For PostgreSQL, you would use pg_dump
                logger.warning("PostgreSQL backup not implemented yet")
                return False
            
            logger.info(f"Database backed up to: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Database backup failed: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
        if self.async_pool:
            asyncio.create_task(self.async_pool.close())

# Global database instance
_advanced_db = None

def get_advanced_database() -> AdvancedDatabaseManager:
    """Get the global advanced database instance"""
    global _advanced_db
    if _advanced_db is None:
        _advanced_db = AdvancedDatabaseManager()
    return _advanced_db

def init_advanced_database(db_type: str = 'sqlite', db_url: str = None) -> AdvancedDatabaseManager:
    """Initialize advanced database"""
    global _advanced_db
    _advanced_db = AdvancedDatabaseManager(db_type, db_url)
    return _advanced_db 