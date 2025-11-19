#!/usr/bin/env python3
"""
Data Manager for Medical AI System
مدير البيانات لنظام الذكاء الاصطناعي الطبي
"""

import os
import json
import csv
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from pathlib import Path
import logging
import sqlite3
import psycopg2
import psycopg2.extras
from dataclasses import dataclass, asdict

@dataclass
class DataSource:
    """Data source configuration"""
    name: str
    type: str  # 'file', 'database', 'api'
    path: str
    format: str  # 'csv', 'json', 'sqlite', 'postgresql'
    schema: Dict[str, Any] = None
    last_updated: str = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now().isoformat()

@dataclass
class DataValidation:
    """Data validation result"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    statistics: Dict[str, Any]

class DataManager:
    """Advanced data management system"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.logger = logging.getLogger('data_manager')
        self.config = config or {}
        self.data_sources = {}
        self.data_cache = {}
        self.validation_rules = {}
        
        # Initialize data directories
        self._setup_directories()
        
        # Load data sources
        self._load_data_sources()
    
    def _setup_directories(self):
        """Setup data directories"""
        directories = [
            'data',
            'data/raw',
            'data/processed',
            'data/validated',
            'data/exports',
            'data/backups'
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _load_data_sources(self):
        """Load data sources configuration"""
        # Default data sources
        default_sources = {
            'patients': DataSource(
                name='patients',
                type='database',
                path='medical_ai.db',
                format='sqlite',
                schema={
                    'id': 'INTEGER PRIMARY KEY',
                    'patient_id': 'VARCHAR(50) UNIQUE',
                    'age': 'INTEGER',
                    'gender': 'INTEGER',
                    'glucose': 'REAL',
                    'bmi': 'REAL',
                    'blood_pressure': 'REAL',
                    'smoking': 'INTEGER',
                    'family_history': 'INTEGER',
                    'exercise_frequency': 'INTEGER',
                    'created_at': 'TIMESTAMP',
                    'updated_at': 'TIMESTAMP'
                }
            ),
            'predictions': DataSource(
                name='predictions',
                type='database',
                path='medical_ai.db',
                format='sqlite',
                schema={
                    'id': 'INTEGER PRIMARY KEY',
                    'patient_id': 'INTEGER',
                    'model_name': 'VARCHAR(100)',
                    'features': 'JSONB',
                    'prediction': 'REAL',
                    'probability': 'REAL',
                    'confidence': 'REAL',
                    'created_at': 'TIMESTAMP'
                }
            ),
            'medical_data': DataSource(
                name='medical_data',
                type='file',
                path='data/medical_data.csv',
                format='csv',
                schema={
                    'age': 'INTEGER',
                    'gender': 'INTEGER',
                    'glucose': 'REAL',
                    'bmi': 'REAL',
                    'blood_pressure': 'REAL',
                    'smoking': 'INTEGER',
                    'family_history': 'INTEGER',
                    'exercise_frequency': 'INTEGER',
                    'target': 'INTEGER'
                }
            )
        }
        
        self.data_sources = default_sources
    
    def add_data_source(self, source: DataSource):
        """Add a new data source"""
        self.data_sources[source.name] = source
        self.logger.info(f"Added data source: {source.name}")
    
    def remove_data_source(self, name: str):
        """Remove a data source"""
        if name in self.data_sources:
            del self.data_sources[name]
            self.logger.info(f"Removed data source: {name}")
    
    def load_data(self, source_name: str, **kwargs) -> pd.DataFrame:
        """Load data from a source"""
        if source_name not in self.data_sources:
            raise ValueError(f"Data source '{source_name}' not found")
        
        source = self.data_sources[source_name]
        
        try:
            if source.type == 'file':
                return self._load_from_file(source, **kwargs)
            elif source.type == 'database':
                return self._load_from_database(source, **kwargs)
            elif source.type == 'api':
                return self._load_from_api(source, **kwargs)
            else:
                raise ValueError(f"Unsupported data source type: {source.type}")
                
        except Exception as e:
            self.logger.error(f"Failed to load data from {source_name}: {e}")
            raise
    
    def _load_from_file(self, source: DataSource, **kwargs) -> pd.DataFrame:
        """Load data from file"""
        file_path = source.path
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if source.format == 'csv':
            return pd.read_csv(file_path, **kwargs)
        elif source.format == 'json':
            return pd.read_json(file_path, **kwargs)
        elif source.format == 'excel':
            return pd.read_excel(file_path, **kwargs)
        else:
            raise ValueError(f"Unsupported file format: {source.format}")
    
    def _load_from_database(self, source: DataSource, query: str = None, **kwargs) -> pd.DataFrame:
        """Load data from database"""
        if source.format == 'sqlite':
            return self._load_from_sqlite(source, query, **kwargs)
        elif source.format == 'postgresql':
            return self._load_from_postgresql(source, query, **kwargs)
        else:
            raise ValueError(f"Unsupported database format: {source.format}")
    
    def _load_from_sqlite(self, source: DataSource, query: str = None, **kwargs) -> pd.DataFrame:
        """Load data from SQLite database"""
        if not query:
            query = f"SELECT * FROM {source.name}"
        
        try:
            conn = sqlite3.connect(source.path)
            df = pd.read_sql_query(query, conn, **kwargs)
            conn.close()
            return df
        except Exception as e:
            self.logger.error(f"SQLite query failed: {e}")
            raise
    
    def _load_from_postgresql(self, source: DataSource, query: str = None, **kwargs) -> pd.DataFrame:
        """Load data from PostgreSQL database"""
        if not query:
            query = f"SELECT * FROM {source.name}"
        
        try:
            conn = psycopg2.connect(source.path)
            df = pd.read_sql_query(query, conn, **kwargs)
            conn.close()
            return df
        except Exception as e:
            self.logger.error(f"PostgreSQL query failed: {e}")
            raise
    
    def _load_from_api(self, source: DataSource, **kwargs) -> pd.DataFrame:
        """Load data from API"""
        import requests
        
        try:
            response = requests.get(source.path, **kwargs)
            response.raise_for_status()
            
            data = response.json()
            return pd.DataFrame(data)
        except Exception as e:
            self.logger.error(f"API request failed: {e}")
            raise
    
    def save_data(self, data: pd.DataFrame, source_name: str, **kwargs):
        """Save data to a source"""
        if source_name not in self.data_sources:
            raise ValueError(f"Data source '{source_name}' not found")
        
        source = self.data_sources[source_name]
        
        try:
            if source.type == 'file':
                self._save_to_file(data, source, **kwargs)
            elif source.type == 'database':
                self._save_to_database(data, source, **kwargs)
            else:
                raise ValueError(f"Cannot save to data source type: {source.type}")
            
            # Update last updated timestamp
            source.last_updated = datetime.now().isoformat()
            
            self.logger.info(f"Data saved to {source_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to save data to {source_name}: {e}")
            raise
    
    def _save_to_file(self, data: pd.DataFrame, source: DataSource, **kwargs):
        """Save data to file"""
        file_path = source.path
        
        # Create directory if it doesn't exist
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        
        if source.format == 'csv':
            data.to_csv(file_path, index=False, **kwargs)
        elif source.format == 'json':
            data.to_json(file_path, orient='records', **kwargs)
        elif source.format == 'excel':
            data.to_excel(file_path, index=False, **kwargs)
        else:
            raise ValueError(f"Unsupported file format: {source.format}")
    
    def _save_to_database(self, data: pd.DataFrame, source: DataSource, **kwargs):
        """Save data to database"""
        if source.format == 'sqlite':
            self._save_to_sqlite(data, source, **kwargs)
        elif source.format == 'postgresql':
            self._save_to_postgresql(data, source, **kwargs)
        else:
            raise ValueError(f"Unsupported database format: {source.format}")
    
    def _save_to_sqlite(self, data: pd.DataFrame, source: DataSource, **kwargs):
        """Save data to SQLite database"""
        try:
            conn = sqlite3.connect(source.path)
            data.to_sql(source.name, conn, if_exists='replace', index=False, **kwargs)
            conn.close()
        except Exception as e:
            self.logger.error(f"SQLite save failed: {e}")
            raise
    
    def _save_to_postgresql(self, data: pd.DataFrame, source: DataSource, **kwargs):
        """Save data to PostgreSQL database"""
        try:
            conn = psycopg2.connect(source.path)
            data.to_sql(source.name, conn, if_exists='replace', index=False, **kwargs)
            conn.close()
        except Exception as e:
            self.logger.error(f"PostgreSQL save failed: {e}")
            raise
    
    def validate_data(self, data: pd.DataFrame, source_name: str) -> DataValidation:
        """Validate data according to schema"""
        if source_name not in self.data_sources:
            raise ValueError(f"Data source '{source_name}' not found")
        
        source = self.data_sources[source_name]
        errors = []
        warnings = []
        
        # Check if schema exists
        if not source.schema:
            warnings.append("No schema defined for validation")
            return DataValidation(True, errors, warnings, {})
        
        # Validate columns
        expected_columns = set(source.schema.keys())
        actual_columns = set(data.columns)
        
        missing_columns = expected_columns - actual_columns
        extra_columns = actual_columns - expected_columns
        
        if missing_columns:
            errors.append(f"Missing columns: {list(missing_columns)}")
        
        if extra_columns:
            warnings.append(f"Extra columns: {list(extra_columns)}")
        
        # Validate data types
        for column, expected_type in source.schema.items():
            if column in data.columns:
                if expected_type == 'INTEGER':
                    if not pd.api.types.is_integer_dtype(data[column]):
                        errors.append(f"Column '{column}' should be integer")
                elif expected_type == 'REAL':
                    if not pd.api.types.is_numeric_dtype(data[column]):
                        errors.append(f"Column '{column}' should be numeric")
                elif expected_type == 'VARCHAR':
                    if not pd.api.types.is_string_dtype(data[column]):
                        warnings.append(f"Column '{column}' should be string")
        
        # Check for null values
        null_counts = data.isnull().sum()
        for column, null_count in null_counts.items():
            if null_count > 0:
                warnings.append(f"Column '{column}' has {null_count} null values")
        
        # Generate statistics
        statistics = {
            'total_rows': len(data),
            'total_columns': len(data.columns),
            'null_counts': null_counts.to_dict(),
            'data_types': data.dtypes.to_dict(),
            'memory_usage': data.memory_usage(deep=True).sum()
        }
        
        is_valid = len(errors) == 0
        
        return DataValidation(is_valid, errors, warnings, statistics)
    
    def process_data(self, data: pd.DataFrame, operations: List[Dict[str, Any]]) -> pd.DataFrame:
        """Apply data processing operations"""
        processed_data = data.copy()
        
        for operation in operations:
            op_type = operation.get('type')
            op_params = operation.get('params', {})
            
            try:
                if op_type == 'filter':
                    # Filter data
                    condition = op_params.get('condition')
                    if condition:
                        processed_data = processed_data.query(condition)
                
                elif op_type == 'transform':
                    # Transform data
                    column = op_params.get('column')
                    transform_type = op_params.get('transform_type')
                    
                    if column and transform_type:
                        if transform_type == 'normalize':
                            processed_data[column] = (processed_data[column] - processed_data[column].mean()) / processed_data[column].std()
                        elif transform_type == 'log':
                            processed_data[column] = np.log(processed_data[column] + 1)
                        elif transform_type == 'sqrt':
                            processed_data[column] = np.sqrt(processed_data[column])
                
                elif op_type == 'aggregate':
                    # Aggregate data
                    group_by = op_params.get('group_by', [])
                    agg_functions = op_params.get('agg_functions', {})
                    
                    if group_by and agg_functions:
                        processed_data = processed_data.groupby(group_by).agg(agg_functions).reset_index()
                
                elif op_type == 'merge':
                    # Merge with another dataset
                    other_source = op_params.get('other_source')
                    merge_keys = op_params.get('merge_keys')
                    merge_type = op_params.get('merge_type', 'inner')
                    
                    if other_source and merge_keys:
                        other_data = self.load_data(other_source)
                        processed_data = processed_data.merge(other_data, on=merge_keys, how=merge_type)
                
                self.logger.info(f"Applied operation: {op_type}")
                
            except Exception as e:
                self.logger.error(f"Failed to apply operation {op_type}: {e}")
                raise
        
        return processed_data
    
    def export_data(self, data: pd.DataFrame, format: str, file_path: str, **kwargs):
        """Export data to different formats"""
        try:
            if format == 'csv':
                data.to_csv(file_path, index=False, **kwargs)
            elif format == 'json':
                data.to_json(file_path, orient='records', **kwargs)
            elif format == 'excel':
                data.to_excel(file_path, index=False, **kwargs)
            elif format == 'parquet':
                data.to_parquet(file_path, **kwargs)
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            self.logger.info(f"Data exported to {file_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to export data: {e}")
            raise
    
    def backup_data(self, source_name: str, backup_path: str = None):
        """Create backup of data source"""
        if source_name not in self.data_sources:
            raise ValueError(f"Data source '{source_name}' not found")
        
        source = self.data_sources[source_name]
        
        if not backup_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = f"data/backups/{source_name}_{timestamp}.backup"
        
        try:
            data = self.load_data(source_name)
            
            # Create backup directory
            Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Save backup
            if source.type == 'file':
                import shutil
                shutil.copy2(source.path, backup_path)
            else:
                self.export_data(data, 'csv', backup_path)
            
            self.logger.info(f"Data backup created: {backup_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to create backup: {e}")
            raise
    
    def get_data_summary(self, source_name: str) -> Dict[str, Any]:
        """Get summary of data source"""
        if source_name not in self.data_sources:
            raise ValueError(f"Data source '{source_name}' not found")
        
        source = self.data_sources[source_name]
        
        try:
            data = self.load_data(source_name)
            
            summary = {
                'source_name': source_name,
                'source_type': source.type,
                'source_path': source.path,
                'source_format': source.format,
                'last_updated': source.last_updated,
                'data_shape': data.shape,
                'columns': list(data.columns),
                'data_types': data.dtypes.to_dict(),
                'null_counts': data.isnull().sum().to_dict(),
                'memory_usage': data.memory_usage(deep=True).sum(),
                'sample_data': data.head().to_dict('records')
            }
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to get data summary: {e}")
            return {
                'source_name': source_name,
                'error': str(e)
            }
    
    def get_all_data_sources(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all data sources"""
        sources_info = {}
        
        for name, source in self.data_sources.items():
            sources_info[name] = {
                'name': source.name,
                'type': source.type,
                'path': source.path,
                'format': source.format,
                'last_updated': source.last_updated,
                'has_schema': source.schema is not None
            }
        
        return sources_info

# Global data manager instance
data_manager = None

def get_data_manager() -> DataManager:
    """Get global data manager instance"""
    global data_manager
    if data_manager is None:
        data_manager = DataManager()
    return data_manager

def init_data_manager(config: Dict[str, Any] = None) -> DataManager:
    """Initialize data manager"""
    global data_manager
    data_manager = DataManager(config)
    return data_manager

def main():
    """Main function for testing"""
    print("📊 Medical AI System - Data Manager")
    print("=" * 50)
    
    # Initialize data manager
    manager = DataManager()
    
    # Show data sources
    print("\n📋 Data Sources:")
    sources = manager.get_all_data_sources()
    for name, info in sources.items():
        print(f"  {name}: {info['type']} ({info['format']})")
    
    # Test data loading
    try:
        print("\n🔍 Testing data loading...")
        
        # Load medical data if it exists
        if os.path.exists('data/medical_data.csv'):
            data = manager.load_data('medical_data')
            print(f"  Loaded {len(data)} rows from medical_data")
            
            # Validate data
            validation = manager.validate_data(data, 'medical_data')
            print(f"  Data validation: {'✅ Valid' if validation.is_valid else '❌ Invalid'}")
            
            if validation.errors:
                print("  Errors:")
                for error in validation.errors:
                    print(f"    - {error}")
            
            if validation.warnings:
                print("  Warnings:")
                for warning in validation.warnings:
                    print(f"    - {warning}")
        
        else:
            print("  No medical_data.csv found")
    
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n✅ Data manager test completed")

if __name__ == '__main__':
    main()
