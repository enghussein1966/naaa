#!/usr/bin/env python3
"""
Backup and Recovery System for Medical AI
نظام النسخ الاحتياطي والاستعادة للذكاء الاصطناعي الطبي
"""

import os
import shutil
import zipfile
import json
import sqlite3
import psycopg2
import psycopg2.extras
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging
import threading
import schedule
import time

class BackupManager:
    """Comprehensive backup and recovery manager"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or self._get_default_config()
        self.logger = logging.getLogger('backup_system')
        self.backup_dir = Path(self.config['backup_directory'])
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup retention settings
        self.retention_days = self.config.get('retention_days', 30)
        self.max_backups = self.config.get('max_backups', 10)
        
        # Database settings
        self.db_config = self.config.get('database', {})
        
        self.logger.info("Backup system initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'backup_directory': 'backups',
            'retention_days': 30,
            'max_backups': 10,
            'database': {
                'type': 'sqlite',
                'path': 'medical_ai.db'
            },
            'include_files': [
                'logs',
                'uploads',
                'models',
                'data'
            ],
            'exclude_patterns': [
                '*.tmp',
                '*.log',
                '__pycache__',
                '*.pyc'
            ]
        }
    
    def create_full_backup(self, backup_name: str = None) -> str:
        """Create full system backup"""
        if not backup_name:
            backup_name = f"full_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.logger.info(f"Creating full backup: {backup_name}")
        
        try:
            backup_path = self.backup_dir / f"{backup_name}.zip"
            
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Backup database
                self._backup_database(zipf)
                
                # Backup files
                self._backup_files(zipf)
                
                # Backup configuration
                self._backup_config(zipf)
                
                # Create backup manifest
                manifest = self._create_backup_manifest(backup_name)
                zipf.writestr('backup_manifest.json', json.dumps(manifest, indent=2))
            
            # Verify backup
            if self._verify_backup(backup_path):
                self.logger.info(f"✅ Full backup created successfully: {backup_path}")
                self._cleanup_old_backups()
                return str(backup_path)
            else:
                self.logger.error("❌ Backup verification failed")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Full backup failed: {e}")
            return None
    
    def _backup_database(self, zipf: zipfile.ZipFile):
        """Backup database"""
        try:
            db_type = self.db_config.get('type', 'sqlite')
            
            if db_type == 'sqlite':
                db_path = self.db_config.get('path', 'medical_ai.db')
                if os.path.exists(db_path):
                    zipf.write(db_path, f"database/{os.path.basename(db_path)}")
                    self.logger.info("Database backed up")
                else:
                    self.logger.warning("Database file not found")
            
            elif db_type == 'postgresql':
                # For PostgreSQL, we would need pg_dump
                self.logger.warning("PostgreSQL backup not implemented")
                
        except Exception as e:
            self.logger.error(f"Database backup failed: {e}")
    
    def _backup_files(self, zipf: zipfile.ZipFile):
        """Backup important files"""
        try:
            include_files = self.config.get('include_files', [])
            exclude_patterns = self.config.get('exclude_patterns', [])
            
            for file_path in include_files:
                if os.path.exists(file_path):
                    if os.path.isfile(file_path):
                        zipf.write(file_path, file_path)
                    elif os.path.isdir(file_path):
                        for root, dirs, files in os.walk(file_path):
                            # Skip excluded patterns
                            dirs[:] = [d for d in dirs if not any(pattern in d for pattern in exclude_patterns)]
                            
                            for file in files:
                                if not any(pattern in file for pattern in exclude_patterns):
                                    file_full_path = os.path.join(root, file)
                                    arcname = os.path.relpath(file_full_path, '.')
                                    zipf.write(file_full_path, arcname)
            
            self.logger.info("Files backed up")
            
        except Exception as e:
            self.logger.error(f"Files backup failed: {e}")
    
    def _backup_config(self, zipf: zipfile.ZipFile):
        """Backup configuration files"""
        try:
            config_files = [
                'config.py',
                '.env',
                'requirements.txt',
                'package.json'
            ]
            
            for config_file in config_files:
                if os.path.exists(config_file):
                    zipf.write(config_file, f"config/{config_file}")
            
            self.logger.info("Configuration backed up")
            
        except Exception as e:
            self.logger.error(f"Configuration backup failed: {e}")
    
    def _create_backup_manifest(self, backup_name: str) -> Dict[str, Any]:
        """Create backup manifest"""
        return {
            'backup_name': backup_name,
            'created_at': datetime.now().isoformat(),
            'backup_type': 'full',
            'system_info': {
                'platform': os.name,
                'python_version': os.sys.version,
                'backup_size': 0  # Will be updated after backup creation
            },
            'database_info': {
                'type': self.db_config.get('type'),
                'path': self.db_config.get('path')
            },
            'files_included': self.config.get('include_files', []),
            'files_excluded': self.config.get('exclude_patterns', [])
        }
    
    def _verify_backup(self, backup_path: Path) -> bool:
        """Verify backup integrity"""
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Check if manifest exists
                if 'backup_manifest.json' not in zipf.namelist():
                    return False
                
                # Check if database exists
                db_type = self.db_config.get('type', 'sqlite')
                if db_type == 'sqlite':
                    db_path = self.db_config.get('path', 'medical_ai.db')
                    if f"database/{os.path.basename(db_path)}" not in zipf.namelist():
                        return False
                
                # Test zip file integrity
                zipf.testzip()
                
            return True
            
        except Exception as e:
            self.logger.error(f"Backup verification failed: {e}")
            return False
    
    def restore_backup(self, backup_path: str, restore_location: str = None) -> bool:
        """Restore from backup"""
        if not os.path.exists(backup_path):
            self.logger.error(f"Backup file not found: {backup_path}")
            return False
        
        self.logger.info(f"Restoring backup: {backup_path}")
        
        try:
            restore_dir = restore_location or '.'
            
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Read manifest
                manifest_data = zipf.read('backup_manifest.json')
                manifest = json.loads(manifest_data.decode('utf-8'))
                
                # Restore database
                self._restore_database(zipf, restore_dir)
                
                # Restore files
                self._restore_files(zipf, restore_dir)
                
                # Restore configuration
                self._restore_config(zipf, restore_dir)
            
            self.logger.info("✅ Backup restored successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Backup restore failed: {e}")
            return False
    
    def _restore_database(self, zipf: zipfile.ZipFile, restore_dir: str):
        """Restore database from backup"""
        try:
            db_type = self.db_config.get('type', 'sqlite')
            
            if db_type == 'sqlite':
                db_path = self.db_config.get('path', 'medical_ai.db')
                db_backup_path = f"database/{os.path.basename(db_path)}"
                
                if db_backup_path in zipf.namelist():
                    # Extract database
                    zipf.extract(db_backup_path, restore_dir)
                    
                    # Move to correct location
                    extracted_path = os.path.join(restore_dir, db_backup_path)
                    target_path = os.path.join(restore_dir, db_path)
                    
                    if extracted_path != target_path:
                        shutil.move(extracted_path, target_path)
                    
                    self.logger.info("Database restored")
                else:
                    self.logger.warning("Database backup not found in archive")
            
        except Exception as e:
            self.logger.error(f"Database restore failed: {e}")
    
    def _restore_files(self, zipf: zipfile.ZipFile, restore_dir: str):
        """Restore files from backup"""
        try:
            # Extract all files except database and config
            for file_info in zipf.infolist():
                if not file_info.filename.startswith(('database/', 'config/')):
                    zipf.extract(file_info, restore_dir)
            
            self.logger.info("Files restored")
            
        except Exception as e:
            self.logger.error(f"Files restore failed: {e}")
    
    def _restore_config(self, zipf: zipfile.ZipFile, restore_dir: str):
        """Restore configuration from backup"""
        try:
            # Extract config files
            for file_info in zipf.infolist():
                if file_info.filename.startswith('config/'):
                    zipf.extract(file_info, restore_dir)
            
            self.logger.info("Configuration restored")
            
        except Exception as e:
            self.logger.error(f"Configuration restore failed: {e}")
    
    def _cleanup_old_backups(self):
        """Clean up old backups based on retention policy"""
        try:
            backup_files = list(self.backup_dir.glob('*.zip'))
            
            if len(backup_files) <= self.max_backups:
                return
            
            # Sort by modification time
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Remove old backups
            for backup_file in backup_files[self.max_backups:]:
                try:
                    backup_file.unlink()
                    self.logger.info(f"Removed old backup: {backup_file.name}")
                except Exception as e:
                    self.logger.error(f"Failed to remove old backup {backup_file.name}: {e}")
            
        except Exception as e:
            self.logger.error(f"Backup cleanup failed: {e}")
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """List available backups"""
        backups = []
        
        try:
            for backup_file in self.backup_dir.glob('*.zip'):
                try:
                    with zipfile.ZipFile(backup_file, 'r') as zipf:
                        manifest_data = zipf.read('backup_manifest.json')
                        manifest = json.loads(manifest_data.decode('utf-8'))
                        
                        backups.append({
                            'name': backup_file.name,
                            'path': str(backup_file),
                            'size': backup_file.stat().st_size,
                            'created_at': manifest.get('created_at'),
                            'backup_type': manifest.get('backup_type'),
                            'modified_at': datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat()
                        })
                except Exception as e:
                    self.logger.error(f"Failed to read backup manifest for {backup_file.name}: {e}")
            
            # Sort by creation time
            backups.sort(key=lambda x: x['created_at'], reverse=True)
            
        except Exception as e:
            self.logger.error(f"Failed to list backups: {e}")
        
        return backups
    
    def schedule_backups(self):
        """Schedule automatic backups"""
        try:
            # Daily backup at 2 AM
            schedule.every().day.at("02:00").do(self.create_full_backup)
            
            # Weekly backup on Sunday at 3 AM
            schedule.every().sunday.at("03:00").do(
                lambda: self.create_full_backup(f"weekly_backup_{datetime.now().strftime('%Y%m%d')}")
            )
            
            # Monthly backup on the 1st at 4 AM
            schedule.every().month.do(
                lambda: self.create_full_backup(f"monthly_backup_{datetime.now().strftime('%Y%m')}")
            )
            
            self.logger.info("Backup schedule configured")
            
        except Exception as e:
            self.logger.error(f"Failed to schedule backups: {e}")
    
    def run_scheduled_backups(self):
        """Run scheduled backups (call this in a separate thread)"""
        self.logger.info("Starting backup scheduler")
        
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                self.logger.error(f"Backup scheduler error: {e}")
                time.sleep(60)

class BackupService:
    """Backup service for API integration"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.backup_manager = BackupManager(config)
        self.logger = logging.getLogger('backup_service')
    
    def create_backup(self, backup_name: str = None) -> Dict[str, Any]:
        """Create backup via API"""
        try:
            backup_path = self.backup_manager.create_full_backup(backup_name)
            
            if backup_path:
                return {
                    'success': True,
                    'backup_path': backup_path,
                    'message': 'Backup created successfully',
                    'timestamp': datetime.now().isoformat()
                }
            else:
                return {
                    'success': False,
                    'message': 'Backup creation failed',
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Backup service error: {e}")
            return {
                'success': False,
                'message': f'Backup service error: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def restore_backup(self, backup_path: str) -> Dict[str, Any]:
        """Restore backup via API"""
        try:
            success = self.backup_manager.restore_backup(backup_path)
            
            return {
                'success': success,
                'message': 'Backup restored successfully' if success else 'Backup restore failed',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Restore service error: {e}")
            return {
                'success': False,
                'message': f'Restore service error: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def list_backups(self) -> Dict[str, Any]:
        """List backups via API"""
        try:
            backups = self.backup_manager.list_backups()
            
            return {
                'success': True,
                'backups': backups,
                'count': len(backups),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"List backups error: {e}")
            return {
                'success': False,
                'message': f'List backups error: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }

# Global backup service instance
backup_service = BackupService()

def get_backup_service() -> BackupService:
    """Get global backup service instance"""
    return backup_service

def init_backup_system(config: Dict[str, Any] = None) -> BackupService:
    """Initialize backup system"""
    service = BackupService(config)
    service.backup_manager.schedule_backups()
    return service

if __name__ == '__main__':
    # Test backup system
    backup_manager = BackupManager()
    
    # Create test backup
    backup_path = backup_manager.create_full_backup('test_backup')
    print(f"Backup created: {backup_path}")
    
    # List backups
    backups = backup_manager.list_backups()
    print(f"Available backups: {len(backups)}")
    for backup in backups:
        print(f"  - {backup['name']} ({backup['size']} bytes)")
