#!/usr/bin/env python3
"""
Database Integration for Medical AI System
Handles all database operations and migrations
"""

import sqlite3
import psycopg2
import logging
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Unified database manager for the medical AI system"""
    
    def __init__(self, db_type='sqlite', connection_string=None):
        self.db_type = db_type
        self.connection_string = connection_string or self._get_default_connection()
        self.connection = None
        
    def _get_default_connection(self) -> str:
        """Get default database connection string"""
        if self.db_type == 'postgresql':
            return os.environ.get('DATABASE_URL', 'postgresql://postgres:password@localhost:5432/medical_ai')
        else:
            return 'medical_ai.db'
            
    def connect(self):
        """Establish database connection"""
        try:
            if self.db_type == 'postgresql':
                self.connection = psycopg2.connect(self.connection_string)
            else:
                self.connection = sqlite3.connect(self.connection_string)
            logger.info(f"Connected to {self.db_type} database")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            return False
            
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
            
    def execute_query(self, query: str, params: tuple = None) -> Optional[List[Dict]]:
        """Execute a query and return results"""
        try:
            if not self.connection:
                self.connect()
                
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            
            if query.strip().upper().startswith('SELECT'):
                columns = [desc[0] for desc in cursor.description]
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                return results
            else:
                self.connection.commit()
                return None
                
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            return None
        finally:
            if cursor:
                cursor.close()
                
    def create_tables(self):
        """Create all necessary tables"""
        tables = {
            'users': '''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    name VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            
            'patients': '''
                CREATE TABLE IF NOT EXISTS patients (
                    id SERIAL PRIMARY KEY,
                    patient_id VARCHAR(50) UNIQUE NOT NULL,
                    age INTEGER NOT NULL,
                    gender INTEGER NOT NULL,
                    glucose REAL NOT NULL,
                    bmi REAL NOT NULL,
                    blood_pressure REAL NOT NULL,
                    exercise_frequency INTEGER NOT NULL,
                    smoking BOOLEAN NOT NULL,
                    family_history BOOLEAN NOT NULL,
                    diabetes_probability REAL NOT NULL,
                    risk_level VARCHAR(20) NOT NULL,
                    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by INTEGER REFERENCES users(id),
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            
            'predictions': '''
                CREATE TABLE IF NOT EXISTS predictions (
                    id SERIAL PRIMARY KEY,
                    patient_id VARCHAR(50) NOT NULL,
                    model_used VARCHAR(50) NOT NULL,
                    features JSONB NOT NULL,
                    prediction INTEGER NOT NULL,
                    probability REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by INTEGER REFERENCES users(id)
                )
            ''',
            
            'model_performance': '''
                CREATE TABLE IF NOT EXISTS model_performance (
                    id SERIAL PRIMARY KEY,
                    model_name VARCHAR(50) NOT NULL,
                    model_version VARCHAR(50) NOT NULL,
                    accuracy REAL NOT NULL,
                    precision REAL NOT NULL,
                    recall REAL NOT NULL,
                    f1_score REAL NOT NULL,
                    auc_score REAL NOT NULL,
                    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            
            'model_coefficients': '''
                CREATE TABLE IF NOT EXISTS model_coefficients (
                    id SERIAL PRIMARY KEY,
                    model_name VARCHAR(50) NOT NULL,
                    model_version VARCHAR(50) NOT NULL,
                    feature_name VARCHAR(50) NOT NULL,
                    coefficient REAL NOT NULL,
                    odds_ratio REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            
            'system_logs': '''
                CREATE TABLE IF NOT EXISTS system_logs (
                    id SERIAL PRIMARY KEY,
                    level VARCHAR(20) NOT NULL,
                    message TEXT NOT NULL,
                    module VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''
        }
        
        for table_name, query in tables.items():
            try:
                self.execute_query(query)
                logger.info(f"Created table: {table_name}")
            except Exception as e:
                logger.error(f"Failed to create table {table_name}: {str(e)}")
                
    def insert_user(self, email: str, password_hash: str, name: str) -> Optional[int]:
        """Insert a new user"""
        query = '''
            INSERT INTO users (email, password_hash, name)
            VALUES (%s, %s, %s)
            RETURNING id
        '''
        result = self.execute_query(query, (email, password_hash, name))
        return result[0]['id'] if result else None
        
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        query = 'SELECT * FROM users WHERE email = %s'
        result = self.execute_query(query, (email,))
        return result[0] if result else None
        
    def insert_patient(self, patient_data: Dict) -> Optional[int]:
        """Insert a new patient"""
        query = '''
            INSERT INTO patients (
                patient_id, age, gender, glucose, bmi, blood_pressure,
                exercise_frequency, smoking, family_history, diabetes_probability,
                risk_level, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        '''
        params = (
            patient_data['patient_id'],
            patient_data['age'],
            patient_data['gender'],
            patient_data['glucose'],
            patient_data['bmi'],
            patient_data['blood_pressure'],
            patient_data['exercise_frequency'],
            patient_data['smoking'],
            patient_data['family_history'],
            patient_data['diabetes_probability'],
            patient_data['risk_level'],
            patient_data.get('created_by')
        )
        result = self.execute_query(query, params)
        return result[0]['id'] if result else None
        
    def get_patients(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get patients with pagination"""
        query = '''
            SELECT * FROM patients 
            ORDER BY prediction_date DESC 
            LIMIT %s OFFSET %s
        '''
        return self.execute_query(query, (limit, offset)) or []
        
    def get_patient_by_id(self, patient_id: str) -> Optional[Dict]:
        """Get patient by ID"""
        query = 'SELECT * FROM patients WHERE patient_id = %s'
        result = self.execute_query(query, (patient_id,))
        return result[0] if result else None
        
    def insert_prediction(self, prediction_data: Dict) -> Optional[int]:
        """Insert a new prediction"""
        query = '''
            INSERT INTO predictions (
                patient_id, model_used, features, prediction, probability, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
        '''
        params = (
            prediction_data['patient_id'],
            prediction_data['model_used'],
            json.dumps(prediction_data['features']),
            prediction_data['prediction'],
            prediction_data['probability'],
            prediction_data.get('created_by')
        )
        result = self.execute_query(query, params)
        return result[0]['id'] if result else None
        
    def insert_model_performance(self, performance_data: Dict) -> Optional[int]:
        """Insert model performance metrics"""
        query = '''
            INSERT INTO model_performance (
                model_name, model_version, accuracy, precision, recall, f1_score, auc_score
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        '''
        params = (
            performance_data['model_name'],
            performance_data['model_version'],
            performance_data['accuracy'],
            performance_data['precision'],
            performance_data['recall'],
            performance_data['f1_score'],
            performance_data['auc_score']
        )
        result = self.execute_query(query, params)
        return result[0]['id'] if result else None
        
    def get_model_performance(self, model_name: str = None) -> List[Dict]:
        """Get model performance data"""
        if model_name:
            query = 'SELECT * FROM model_performance WHERE model_name = %s ORDER BY training_date DESC'
            return self.execute_query(query, (model_name,)) or []
        else:
            query = 'SELECT * FROM model_performance ORDER BY training_date DESC'
            return self.execute_query(query) or []
            
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        stats = {}
        
        # Total patients
        result = self.execute_query('SELECT COUNT(*) as count FROM patients')
        stats['total_patients'] = result[0]['count'] if result else 0
        
        # Predictions today
        result = self.execute_query('''
            SELECT COUNT(*) as count FROM predictions 
            WHERE DATE(created_at) = CURRENT_DATE
        ''')
        stats['predictions_today'] = result[0]['count'] if result else 0
        
        # High risk cases
        result = self.execute_query('''
            SELECT COUNT(*) as count FROM patients 
            WHERE risk_level = 'High'
        ''')
        stats['high_risk_cases'] = result[0]['count'] if result else 0
        
        # Model accuracy (latest)
        result = self.execute_query('''
            SELECT accuracy FROM model_performance 
            ORDER BY training_date DESC LIMIT 1
        ''')
        stats['model_accuracy'] = result[0]['accuracy'] if result else 0.0
        
        return stats
        
    def log_system_event(self, level: str, message: str, module: str):
        """Log system events"""
        query = '''
            INSERT INTO system_logs (level, message, module)
            VALUES (%s, %s, %s)
        '''
        self.execute_query(query, (level, message, module))
        
    def backup_database(self, backup_path: str):
        """Create database backup"""
        try:
            if self.db_type == 'sqlite':
                import shutil
                shutil.copy2(self.connection_string, backup_path)
                logger.info(f"SQLite backup created: {backup_path}")
            else:
                # PostgreSQL backup
                import subprocess
                subprocess.run([
                    'pg_dump', '-h', 'localhost', '-U', 'postgres', 
                    '-d', 'medical_ai', '-f', backup_path
                ], check=True)
                logger.info(f"PostgreSQL backup created: {backup_path}")
        except Exception as e:
            logger.error(f"Backup failed: {str(e)}")
            
    def migrate_data(self, source_db: str, target_db: str):
        """Migrate data between databases"""
        try:
            # Connect to source database
            source_manager = DatabaseManager(self.db_type, source_db)
            source_manager.connect()
            
            # Connect to target database
            target_manager = DatabaseManager(self.db_type, target_db)
            target_manager.connect()
            
            # Migrate tables
            tables = ['users', 'patients', 'predictions', 'model_performance', 'model_coefficients']
            
            for table in tables:
                logger.info(f"Migrating table: {table}")
                data = source_manager.execute_query(f'SELECT * FROM {table}')
                
                if data:
                    for row in data:
                        # Remove id field for auto-increment
                        row.pop('id', None)
                        row.pop('created_at', None)
                        row.pop('updated_at', None)
                        
                        # Build insert query
                        columns = ', '.join(row.keys())
                        placeholders = ', '.join(['%s'] * len(row))
                        query = f'INSERT INTO {table} ({columns}) VALUES ({placeholders})'
                        
                        target_manager.execute_query(query, tuple(row.values()))
                        
            logger.info("Data migration completed successfully")
            
        except Exception as e:
            logger.error(f"Data migration failed: {str(e)}")
        finally:
            source_manager.disconnect()
            target_manager.disconnect()

def main():
    """Main function for database operations"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Database Management for Medical AI System")
    parser.add_argument('--action', choices=['init', 'backup', 'migrate', 'stats'], required=True)
    parser.add_argument('--db-type', choices=['sqlite', 'postgresql'], default='sqlite')
    parser.add_argument('--connection-string', help='Database connection string')
    parser.add_argument('--backup-path', help='Backup file path')
    parser.add_argument('--source-db', help='Source database for migration')
    parser.add_argument('--target-db', help='Target database for migration')
    
    args = parser.parse_args()
    
    # Initialize database manager
    db_manager = DatabaseManager(args.db_type, args.connection_string)
    
    if args.action == 'init':
        logger.info("Initializing database...")
        db_manager.connect()
        db_manager.create_tables()
        logger.info("Database initialization completed")
        
    elif args.action == 'backup':
        if not args.backup_path:
            logger.error("Backup path is required")
            return
        logger.info("Creating database backup...")
        db_manager.connect()
        db_manager.backup_database(args.backup_path)
        
    elif args.action == 'migrate':
        if not args.source_db or not args.target_db:
            logger.error("Source and target databases are required")
            return
        logger.info("Migrating data...")
        db_manager.migrate_data(args.source_db, args.target_db)
        
    elif args.action == 'stats':
        logger.info("Getting system statistics...")
        db_manager.connect()
        stats = db_manager.get_statistics()
        print(json.dumps(stats, indent=2))
        
    db_manager.disconnect()

if __name__ == '__main__':
    main() 