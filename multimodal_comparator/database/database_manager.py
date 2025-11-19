#!/usr/bin/env python3
"""
Database Manager for Medical AI Logistic Regression
Handles database operations, data migration, and maintenance
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from typing import Dict, List, Optional

class DatabaseManager:
    def __init__(self, db_path: str = 'medical_ai.db'):
        self.db_path = db_path
        self.connection = None
        
    def connect(self):
        """Connect to the database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            print(f"Connected to database: {self.db_path}")
            return True
        except Exception as e:
            print(f"Error connecting to database: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from the database"""
        if self.connection:
            self.connection.close()
            print("Disconnected from database")
    
    def create_tables(self):
        """Create database tables"""
        try:
            cursor = self.connection.cursor()
            
            # Create patients table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT UNIQUE NOT NULL,
                    age INTEGER NOT NULL,
                    glucose REAL NOT NULL,
                    bmi REAL NOT NULL,
                    blood_pressure REAL NOT NULL,
                    smoking BOOLEAN NOT NULL,
                    family_history BOOLEAN NOT NULL,
                    diabetes_probability REAL NOT NULL,
                    risk_level TEXT NOT NULL,
                    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create model_performance table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS model_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_version TEXT NOT NULL,
                    accuracy REAL NOT NULL,
                    precision REAL NOT NULL,
                    recall REAL NOT NULL,
                    f1_score REAL NOT NULL,
                    auc_score REAL NOT NULL,
                    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create model_coefficients table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS model_coefficients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_version TEXT NOT NULL,
                    feature_name TEXT NOT NULL,
                    coefficient REAL NOT NULL,
                    odds_ratio REAL NOT NULL
                )
            ''')
            
            # Create audit_log table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.connection.commit()
            print("Database tables created successfully")
            return True
            
        except Exception as e:
            print(f"Error creating tables: {e}")
            return False
    
    def insert_patient(self, patient_data: Dict) -> bool:
        """Insert a new patient record"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                INSERT INTO patients (
                    patient_id, age, glucose, bmi, blood_pressure,
                    smoking, family_history, diabetes_probability, risk_level
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_data['patient_id'],
                patient_data['age'],
                patient_data['glucose'],
                patient_data['bmi'],
                patient_data['blood_pressure'],
                patient_data['smoking'],
                patient_data['family_history'],
                patient_data['diabetes_probability'],
                patient_data['risk_level']
            ))
            
            self.connection.commit()
            
            # Log the action
            self.log_action('INSERT_PATIENT', f"Patient {patient_data['patient_id']} added")
            
            return True
            
        except Exception as e:
            print(f"Error inserting patient: {e}")
            return False
    
    def get_patients(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get patient records with pagination"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM patients 
                ORDER BY prediction_date DESC 
                LIMIT ? OFFSET ?
            ''', (limit, offset))
            
            patients = []
            for row in cursor.fetchall():
                patients.append(dict(row))
            
            return patients
            
        except Exception as e:
            print(f"Error getting patients: {e}")
            return []
    
    def get_patient_by_id(self, patient_id: str) -> Optional[Dict]:
        """Get a specific patient by ID"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM patients WHERE patient_id = ?
            ''', (patient_id,))
            
            row = cursor.fetchone()
            return dict(row) if row else None
            
        except Exception as e:
            print(f"Error getting patient: {e}")
            return None
    
    def insert_model_performance(self, performance_data: Dict) -> bool:
        """Insert model performance metrics"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                INSERT INTO model_performance (
                    model_version, accuracy, precision, recall, f1_score, auc_score
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                performance_data['model_version'],
                performance_data['accuracy'],
                performance_data['precision'],
                performance_data['recall'],
                performance_data['f1_score'],
                performance_data['auc_score']
            ))
            
            self.connection.commit()
            
            # Log the action
            self.log_action('INSERT_PERFORMANCE', f"Performance metrics for {performance_data['model_version']} added")
            
            return True
            
        except Exception as e:
            print(f"Error inserting performance: {e}")
            return False
    
    def insert_model_coefficients(self, coefficients_data: List[Dict]) -> bool:
        """Insert model coefficients"""
        try:
            cursor = self.connection.cursor()
            
            for coef_data in coefficients_data:
                cursor.execute('''
                    INSERT INTO model_coefficients (
                        model_version, feature_name, coefficient, odds_ratio
                    ) VALUES (?, ?, ?, ?)
                ''', (
                    coef_data['model_version'],
                    coef_data['feature_name'],
                    coef_data['coefficient'],
                    coef_data['odds_ratio']
                ))
            
            self.connection.commit()
            
            # Log the action
            self.log_action('INSERT_COEFFICIENTS', f"Coefficients for {coefficients_data[0]['model_version']} added")
            
            return True
            
        except Exception as e:
            print(f"Error inserting coefficients: {e}")
            return False
    
    def get_latest_performance(self) -> Optional[Dict]:
        """Get the latest model performance metrics"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM model_performance 
                ORDER BY training_date DESC 
                LIMIT 1
            ''')
            
            row = cursor.fetchone()
            return dict(row) if row else None
            
        except Exception as e:
            print(f"Error getting performance: {e}")
            return None
    
    def get_model_coefficients(self, model_version: str = 'v1.0') -> List[Dict]:
        """Get model coefficients for a specific version"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM model_coefficients 
                WHERE model_version = ?
                ORDER BY feature_name
            ''', (model_version,))
            
            coefficients = []
            for row in cursor.fetchall():
                coefficients.append(dict(row))
            
            return coefficients
            
        except Exception as e:
            print(f"Error getting coefficients: {e}")
            return []
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        try:
            cursor = self.connection.cursor()
            
            # Patient statistics
            cursor.execute('SELECT COUNT(*) FROM patients')
            total_patients = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM patients WHERE risk_level = "HIGH RISK"')
            high_risk = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM patients WHERE risk_level = "MEDIUM RISK"')
            medium_risk = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM patients WHERE risk_level = "LOW RISK"')
            low_risk = cursor.fetchone()[0]
            
            # Average metrics
            cursor.execute('SELECT AVG(diabetes_probability) FROM patients')
            avg_probability = cursor.fetchone()[0] or 0
            
            cursor.execute('SELECT AVG(age) FROM patients')
            avg_age = cursor.fetchone()[0] or 0
            
            cursor.execute('SELECT AVG(glucose) FROM patients')
            avg_glucose = cursor.fetchone()[0] or 0
            
            return {
                'total_patients': total_patients,
                'high_risk_patients': high_risk,
                'medium_risk_patients': medium_risk,
                'low_risk_patients': low_risk,
                'average_probability': avg_probability,
                'average_age': avg_age,
                'average_glucose': avg_glucose
            }
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
    
    def export_data(self, table_name: str, filename: str = None) -> bool:
        """Export table data to CSV"""
        try:
            if filename is None:
                filename = f"{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            query = f"SELECT * FROM {table_name}"
            df = pd.read_sql_query(query, self.connection)
            df.to_csv(filename, index=False)
            
            print(f"Data exported to {filename}")
            return True
            
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
    
    def backup_database(self, backup_path: str = None) -> bool:
        """Create a backup of the database"""
        try:
            if backup_path is None:
                backup_path = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            
            backup_conn = sqlite3.connect(backup_path)
            self.connection.backup(backup_conn)
            backup_conn.close()
            
            print(f"Database backed up to {backup_path}")
            return True
            
        except Exception as e:
            print(f"Error backing up database: {e}")
            return False
    
    def log_action(self, action: str, details: str = None):
        """Log an action to the audit log"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                INSERT INTO audit_log (action, details) VALUES (?, ?)
            ''', (action, details))
            
            self.connection.commit()
            
        except Exception as e:
            print(f"Error logging action: {e}")
    
    def get_audit_log(self, limit: int = 100) -> List[Dict]:
        """Get audit log entries"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM audit_log 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            logs = []
            for row in cursor.fetchall():
                logs.append(dict(row))
            
            return logs
            
        except Exception as e:
            print(f"Error getting audit log: {e}")
            return []
    
    def cleanup_old_data(self, days: int = 90) -> bool:
        """Clean up old data (older than specified days)"""
        try:
            cursor = self.connection.cursor()
            
            # Delete old patients
            cursor.execute('''
                DELETE FROM patients 
                WHERE prediction_date < datetime('now', '-{} days')
            '''.format(days))
            
            deleted_patients = cursor.rowcount
            
            # Delete old audit logs
            cursor.execute('''
                DELETE FROM audit_log 
                WHERE timestamp < datetime('now', '-{} days')
            '''.format(days))
            
            deleted_logs = cursor.rowcount
            
            self.connection.commit()
            
            print(f"Cleaned up {deleted_patients} old patient records and {deleted_logs} old log entries")
            return True
            
        except Exception as e:
            print(f"Error cleaning up data: {e}")
            return False

def main():
    """Main function for database management"""
    db_manager = DatabaseManager()
    
    if db_manager.connect():
        # Create tables
        db_manager.create_tables()
        
        # Example usage
        print("\n=== Database Statistics ===")
        stats = db_manager.get_statistics()
        for key, value in stats.items():
            print(f"{key}: {value}")
        
        # Export data
        print("\n=== Exporting Data ===")
        db_manager.export_data('patients', 'patients_export.csv')
        
        # Backup database
        print("\n=== Creating Backup ===")
        db_manager.backup_database()
        
        # Get audit log
        print("\n=== Recent Audit Log ===")
        logs = db_manager.get_audit_log(10)
        for log in logs:
            print(f"{log['timestamp']}: {log['action']} - {log['details']}")
        
        db_manager.disconnect()

if __name__ == "__main__":
    main() 