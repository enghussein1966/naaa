#!/usr/bin/env python3
"""
Database backup system for Medical AI System
"""
import os
import sys
import shutil
import sqlite3
import argparse
from datetime import datetime
from pathlib import Path
import subprocess
from typing import Optional

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__))
sys.path.append(backend_path)

from config import config


class DatabaseBackup:
    """Database backup system"""
    
    def __init__(self, backup_dir: str = "backups"):
        """Initialize backup system"""
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
    
    def backup_sqlite(self, db_path: str) -> Optional[str]:
        """
        Backup SQLite database
        
        Args:
            db_path: Path to SQLite database file
            
        Returns:
            Path to backup file or None if failed
        """
        try:
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"medical_ai_backup_{timestamp}.db"
            backup_path = self.backup_dir / backup_filename
            
            # Connect to database
            conn = sqlite3.connect(db_path)
            
            # Create backup
            backup_conn = sqlite3.connect(str(backup_path))
            conn.backup(backup_conn)
            
            # Close connections
            conn.close()
            backup_conn.close()
            
            print(f"✅ SQLite database backed up to: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            print(f"❌ Error backing up SQLite database: {e}")
            return None
    
    def backup_postgresql(self, db_url: str) -> Optional[str]:
        """
        Backup PostgreSQL database using pg_dump
        
        Args:
            db_url: PostgreSQL database URL
            
        Returns:
            Path to backup file or None if failed
        """
        try:
            # Parse database URL
            # Format: postgresql://user:password@host:port/database
            from urllib.parse import urlparse
            parsed = urlparse(db_url)
            
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"medical_ai_backup_{timestamp}.sql"
            backup_path = self.backup_dir / backup_filename
            
            # Build pg_dump command
            cmd = [
                "pg_dump",
                f"--host={parsed.hostname}",
                f"--port={parsed.port or 5432}",
                f"--username={parsed.username}",
                f"--dbname={parsed.path[1:]}",  # Remove leading slash
                "--no-password",
                "--file", str(backup_path)
            ]
            
            # Set password environment variable
            env = os.environ.copy()
            if parsed.password:
                env["PGPASSWORD"] = parsed.password
            
            # Run pg_dump
            result = subprocess.run(
                cmd, env=env, capture_output=True, text=True
            )
            
            if result.returncode == 0:
                print(f"✅ PostgreSQL database backed up to: {backup_path}")
                return str(backup_path)
            else:
                print(
                    f"❌ Error backing up PostgreSQL database: {result.stderr}"
                )
                return None
                
        except Exception as e:
            print(f"❌ Error backing up PostgreSQL database: {e}")
            return None
    
    def backup_database(self) -> Optional[str]:
        """
        Backup database based on current configuration
        
        Returns:
            Path to backup file or None if failed
        """
        if config.DB_MODE == 'sqlite':
            db_path = config.SQLITE_DB_PATH
            if not os.path.exists(db_path):
                print(f"❌ SQLite database not found: {db_path}")
                return None
            return self.backup_sqlite(db_path)
        else:
            db_url = config.get_database_url()
            if db_url.startswith('postgresql://'):
                return self.backup_postgresql(db_url)
            else:
                print(f"❌ Unsupported database type: {config.DB_MODE}")
                return None
    
    def list_backups(self) -> list:
        """
        List all available backups
        
        Returns:
            List of backup files
        """
        backups = []
        for file_path in self.backup_dir.glob("medical_ai_backup_*"):
            backups.append({
                'name': file_path.name,
                'path': str(file_path),
                'size': file_path.stat().st_size,
                'modified': datetime.fromtimestamp(file_path.stat().st_mtime)
            })
        return sorted(backups, key=lambda x: x['modified'], reverse=True)
    
    def cleanup_old_backups(self, keep_count: int = 10):
        """
        Remove old backups, keeping only the most recent ones
        
        Args:
            keep_count: Number of recent backups to keep
        """
        backups = self.list_backups()
        if len(backups) <= keep_count:
            return
        
        # Remove oldest backups
        for backup in backups[keep_count:]:
            try:
                os.remove(backup['path'])
                print(f"🗑️  Removed old backup: {backup['name']}")
            except Exception as e:
                print(f"❌ Error removing backup {backup['name']}: {e}")
    
    def restore_backup(
        self, 
        backup_path: str, 
        target_db_path: Optional[str] = None
    ) -> bool:
        """
        Restore database from backup
        
        Args:
            backup_path: Path to backup file
            target_db_path: Target database path (for SQLite)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(backup_path):
                print(f"❌ Backup file not found: {backup_path}")
                return False
            
            if config.DB_MODE == 'sqlite':
                # For SQLite, simply copy the backup file
                target_path = target_db_path or config.SQLITE_DB_PATH
                shutil.copy2(backup_path, target_path)
                print(f"✅ Database restored from: {backup_path}")
                return True
            else:
                print(
                    (
                        "❌ Restore functionality for PostgreSQL "
                        "not implemented yet"
                    )
                )
                return False
                
        except Exception as e:
            print(f"❌ Error restoring database: {e}")
            return False


def main():
    """Main function for command-line interface"""
    parser = argparse.ArgumentParser(
        description="Medical AI System Database Backup"
    )
    parser.add_argument(
        "--backup", 
        action="store_true", 
        help="Create a database backup"
    )
    parser.add_argument(
        "--list", 
        action="store_true", 
        help="List all available backups"
    )
    parser.add_argument(
        "--cleanup", 
        type=int, 
        metavar="N",
        help="Clean up old backups, keeping N most recent"
    )
    parser.add_argument(
        "--restore", 
        metavar="BACKUP_FILE",
        help="Restore database from backup file"
    )
    parser.add_argument(
        "--target", 
        metavar="TARGET_DB",
        help="Target database path for restore (SQLite only)"
    )
    
    args = parser.parse_args()
    
    # Initialize backup system
    backup_system = DatabaseBackup()
    
    if args.backup:
        # Create backup
        backup_path = backup_system.backup_database()
        if backup_path:
            print("✅ Backup completed successfully")
        else:
            print("❌ Backup failed")
            return 1
            
    elif args.list:
        # List backups
        backups = backup_system.list_backups()
        if backups:
            print("🗄️  Available backups:")
            for backup in backups:
                size_mb = backup['size'] / (1024 * 1024)
                print(
                    (
                        f"  {backup['name']} ({size_mb:.2f} MB) "
                        f"- {backup['modified']}"
                    )
                )
        else:
            print("📭 No backups found")
            
    elif args.cleanup is not None:
        # Clean up old backups
        print(
            f"🧹 Cleaning up old backups, keeping {args.cleanup} most recent..."
        )
        backup_system.cleanup_old_backups(args.cleanup)
        print("✅ Cleanup completed")
        
    elif args.restore:
        # Restore backup
        if backup_system.restore_backup(args.restore, args.target):
            print("✅ Restore completed successfully")
        else:
            print("❌ Restore failed")
            return 1
            
    else:
        # Show help if no arguments provided
        parser.print_help()
        
    return 0


if __name__ == "__main__":
    sys.exit(main())