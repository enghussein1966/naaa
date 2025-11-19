#!/usr/bin/env python3
"""
Script to run database backup
"""
import sys
import os

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__))
sys.path.append(backend_path)

from backup_db import DatabaseBackup


def main():
    """Run database backup"""
    print("🚀 Starting database backup...")
    
    # Initialize backup system
    backup_system = DatabaseBackup()
    
    # Create backup
    backup_path = backup_system.backup_database()
    
    if backup_path:
        print("✅ Database backup completed successfully")
        
        # Clean up old backups (keep last 10)
        backup_system.cleanup_old_backups(10)
        
        return 0
    else:
        print("❌ Database backup failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())