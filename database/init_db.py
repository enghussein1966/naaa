#!/usr/bin/env python3
"""
Database initialization script for SQLite development
"""
import os
import sqlite3
import sys


def init_database():
    """Initialize the SQLite database with the schema"""
    try:
        # Add backend to path and import config
        backend_path = os.path.join(os.path.dirname(__file__), '..', 'backend')
        sys.path.append(backend_path)
        from config import config
        
        # Ensure database directory exists
        db_dir = os.path.dirname(config.SQLITE_DB_PATH)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
            print(f"Created database directory: {db_dir}")
        
        # Connect to database
        conn = sqlite3.connect(config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        # Read and execute schema
        schema_file = 'init_schema.sql'
        schema_path = os.path.join(os.path.dirname(__file__), schema_file)
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        # Split by semicolon and execute each statement
        statements = schema_sql.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement:
                try:
                    cursor.execute(statement)
                except sqlite3.Error as e:
                    print(f"Warning: Could not execute statement: {e}")
        
        conn.commit()
        conn.close()
        
        db_path = config.SQLITE_DB_PATH
        success_msg = f"✅ Database initialized successfully at {db_path}"
        print(success_msg)
        return True
        
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False


if __name__ == "__main__":
    if init_database():
        print("🎉 Database setup complete!")
    else:
        print("💥 Database setup failed!")
        sys.exit(1)