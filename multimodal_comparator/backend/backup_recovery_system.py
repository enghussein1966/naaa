"""
Backup and Recovery System for Medical AI Platform
نظام النسخ الاحتياطي والاسترداد لمنصة الذكاء الاصطناعي الطبي
"""

import os
import json
import logging
import time
import shutil
import zipfile
import hashlib
import sqlite3
import psycopg2
import pymongo
import redis
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import threading
import schedule
import subprocess
import tarfile
import gzip
from flask import Flask, request, jsonify
from flask_cors import CORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class BackupConfig:
    """Backup configuration"""
    backup_dir: str = "backups"
    retention_days: int = 30
    compression: bool = True
    encryption: bool = True
    auto_backup: bool = True
    backup_interval_hours: int = 24
    max_backup_size_gb: int = 10

@dataclass
class BackupInfo:
    """Backup information"""
    backup_id: str
    timestamp: datetime
    backup_type: str
    database_name: str
    file_path: str
    file_size_bytes: int
    checksum: str
    status: str
    duration_seconds: float
    compression_ratio: float = 1.0

class DatabaseBackupManager:
    """Database backup and recovery manager"""
    
    def __init__(self, config: BackupConfig):
        self.config = config
        self.backup_dir = Path(config.backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        self.backup_history = []
        
        # Database configurations
        self.databases = {
            "main": {
                "type": "sqlite",
                "path": "medical_ai.db",
                "description": "Main medical AI database"
            },
            "clinical": {
                "type": "postgresql",
                "host": "localhost",
                "port": 5432,
                "database": "clinical_db",
                "username": "medical_user",
                "password": "medical_pass",
                "description": "Clinical system database"
            },
            "analytics": {
                "type": "sqlite",
                "path": "analytics_medical.db",
                "description": "Analytics database"
            },
            "saas": {
                "type": "sqlite",
                "path": "saas_subscriptions.db",
                "description": "SaaS subscriptions database"
            },
            "redis": {
                "type": "redis",
                "host": "localhost",
                "port": 6379,
                "description": "Redis cache database"
            }
        }
    
    def create_backup_id(self) -> str:
        """Create unique backup ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = hashlib.md5(str(time.time()).encode()).hexdigest()[:8]
        return f"backup_{timestamp}_{random_suffix}"
    
    def backup_sqlite_database(self, db_name: str, db_config: Dict[str, Any]) -> BackupInfo:
        """Backup SQLite database"""
        start_time = time.time()
        backup_id = self.create_backup_id()
        
        try:
            # Source database path
            source_path = Path(db_config["path"])
            if not source_path.exists():
                raise FileNotFoundError(f"Database file not found: {source_path}")
            
            # Backup file path
            backup_filename = f"{backup_id}_{db_name}.db"
            if self.config.compression:
                backup_filename += ".gz"
            
            backup_path = self.backup_dir / backup_filename
            
            # Create backup
            if self.config.compression:
                with open(source_path, 'rb') as f_in:
                    with gzip.open(backup_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            else:
                shutil.copy2(source_path, backup_path)
            
            # Calculate file size and checksum
            file_size = backup_path.stat().st_size
            checksum = self._calculate_file_checksum(backup_path)
            
            # Calculate compression ratio
            original_size = source_path.stat().st_size
            compression_ratio = original_size / file_size if file_size > 0 else 1.0
            
            duration = time.time() - start_time
            
            backup_info = BackupInfo(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type="sqlite",
                database_name=db_name,
                file_path=str(backup_path),
                file_size_bytes=file_size,
                checksum=checksum,
                status="completed",
                duration_seconds=duration,
                compression_ratio=compression_ratio
            )
            
            self.backup_history.append(backup_info)
            logger.info(f"SQLite backup completed: {db_name} -> {backup_path}")
            
            return backup_info
            
        except Exception as e:
            logger.error(f"SQLite backup failed for {db_name}: {e}")
            return BackupInfo(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type="sqlite",
                database_name=db_name,
                file_path="",
                file_size_bytes=0,
                checksum="",
                status="failed",
                duration_seconds=time.time() - start_time
            )
    
    def backup_postgresql_database(self, db_name: str, db_config: Dict[str, Any]) -> BackupInfo:
        """Backup PostgreSQL database using pg_dump"""
        start_time = time.time()
        backup_id = self.create_backup_id()
        
        try:
            # Backup file path
            backup_filename = f"{backup_id}_{db_name}.sql"
            if self.config.compression:
                backup_filename += ".gz"
            
            backup_path = self.backup_dir / backup_filename
            
            # Build pg_dump command
            cmd = [
                "pg_dump",
                "-h", db_config["host"],
                "-p", str(db_config["port"]),
                "-U", db_config["username"],
                "-d", db_config["database"],
                "-f", str(backup_path)
            ]
            
            # Set password environment variable
            env = os.environ.copy()
            env["PGPASSWORD"] = db_config["password"]
            
            # Execute pg_dump
            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                raise Exception(f"pg_dump failed: {result.stderr}")
            
            # Compress if needed
            if self.config.compression:
                compressed_path = backup_path.with_suffix(backup_path.suffix + ".gz")
                with open(backup_path, 'rb') as f_in:
                    with gzip.open(compressed_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                backup_path.unlink()  # Remove uncompressed file
                backup_path = compressed_path
            
            # Calculate file size and checksum
            file_size = backup_path.stat().st_size
            checksum = self._calculate_file_checksum(backup_path)
            
            duration = time.time() - start_time
            
            backup_info = BackupInfo(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type="postgresql",
                database_name=db_name,
                file_path=str(backup_path),
                file_size_bytes=file_size,
                checksum=checksum,
                status="completed",
                duration_seconds=duration
            )
            
            self.backup_history.append(backup_info)
            logger.info(f"PostgreSQL backup completed: {db_name} -> {backup_path}")
            
            return backup_info
            
        except Exception as e:
            logger.error(f"PostgreSQL backup failed for {db_name}: {e}")
            return BackupInfo(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type="postgresql",
                database_name=db_name,
                file_path="",
                file_size_bytes=0,
                checksum="",
                status="failed",
                duration_seconds=time.time() - start_time
            )
    
    def backup_redis_database(self, db_name: str, db_config: Dict[str, Any]) -> BackupInfo:
        """Backup Redis database"""
        start_time = time.time()
        backup_id = self.create_backup_id()
        
        try:
            import redis
            
            # Connect to Redis
            r = redis.Redis(
                host=db_config["host"],
                port=db_config["port"],
                decode_responses=True
            )
            
            # Get all keys and their values
            all_data = {}
            for key in r.keys("*"):
                key_type = r.type(key)
                if key_type == "string":
                    all_data[key] = {"type": "string", "value": r.get(key)}
                elif key_type == "hash":
                    all_data[key] = {"type": "hash", "value": r.hgetall(key)}
                elif key_type == "list":
                    all_data[key] = {"type": "list", "value": r.lrange(key, 0, -1)}
                elif key_type == "set":
                    all_data[key] = {"type": "set", "value": list(r.smembers(key))}
                elif key_type == "zset":
                    all_data[key] = {"type": "zset", "value": r.zrange(key, 0, -1, withscores=True)}
            
            # Save to JSON file
            backup_filename = f"{backup_id}_{db_name}.json"
            if self.config.compression:
                backup_filename += ".gz"
            
            backup_path = self.backup_dir / backup_filename
            
            if self.config.compression:
                with gzip.open(backup_path, 'wt', encoding='utf-8') as f:
                    json.dump(all_data, f, indent=2, ensure_ascii=False)
            else:
                with open(backup_path, 'w', encoding='utf-8') as f:
                    json.dump(all_data, f, indent=2, ensure_ascii=False)
            
            # Calculate file size and checksum
            file_size = backup_path.stat().st_size
            checksum = self._calculate_file_checksum(backup_path)
            
            duration = time.time() - start_time
            
            backup_info = BackupInfo(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type="redis",
                database_name=db_name,
                file_path=str(backup_path),
                file_size_bytes=file_size,
                checksum=checksum,
                status="completed",
                duration_seconds=duration
            )
            
            self.backup_history.append(backup_info)
            logger.info(f"Redis backup completed: {db_name} -> {backup_path}")
            
            return backup_info
            
        except Exception as e:
            logger.error(f"Redis backup failed for {db_name}: {e}")
            return BackupInfo(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type="redis",
                database_name=db_name,
                file_path="",
                file_size_bytes=0,
                checksum="",
                status="failed",
                duration_seconds=time.time() - start_time
            )
    
    def backup_all_databases(self) -> Dict[str, BackupInfo]:
        """Backup all databases"""
        results = {}
        
        for db_name, db_config in self.databases.items():
            logger.info(f"Starting backup for {db_name}...")
            
            if db_config["type"] == "sqlite":
                results[db_name] = self.backup_sqlite_database(db_name, db_config)
            elif db_config["type"] == "postgresql":
                results[db_name] = self.backup_postgresql_database(db_name, db_config)
            elif db_config["type"] == "redis":
                results[db_name] = self.backup_redis_database(db_name, db_config)
        
        # Clean up old backups
        self._cleanup_old_backups()
        
        return results
    
    def restore_sqlite_database(self, backup_info: BackupInfo, target_path: str) -> bool:
        """Restore SQLite database from backup"""
        try:
            backup_path = Path(backup_info.file_path)
            if not backup_path.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
            # Verify checksum
            if not self._verify_file_checksum(backup_path, backup_info.checksum):
                raise ValueError("Backup file checksum verification failed")
            
            # Restore database
            if backup_path.suffix == ".gz":
                with gzip.open(backup_path, 'rb') as f_in:
                    with open(target_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            else:
                shutil.copy2(backup_path, target_path)
            
            logger.info(f"SQLite database restored: {backup_path} -> {target_path}")
            return True
            
        except Exception as e:
            logger.error(f"SQLite restore failed: {e}")
            return False
    
    def restore_postgresql_database(self, backup_info: BackupInfo, db_config: Dict[str, Any]) -> bool:
        """Restore PostgreSQL database from backup"""
        try:
            backup_path = Path(backup_info.file_path)
            if not backup_path.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
            # Verify checksum
            if not self._verify_file_checksum(backup_path, backup_info.checksum):
                raise ValueError("Backup file checksum verification failed")
            
            # Create temporary file for restoration
            temp_path = backup_path.with_suffix(".sql")
            
            # Decompress if needed
            if backup_path.suffix == ".gz":
                with gzip.open(backup_path, 'rb') as f_in:
                    with open(temp_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            else:
                shutil.copy2(backup_path, temp_path)
            
            # Build psql command
            cmd = [
                "psql",
                "-h", db_config["host"],
                "-p", str(db_config["port"]),
                "-U", db_config["username"],
                "-d", db_config["database"],
                "-f", str(temp_path)
            ]
            
            # Set password environment variable
            env = os.environ.copy()
            env["PGPASSWORD"] = db_config["password"]
            
            # Execute psql
            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True
            )
            
            # Clean up temporary file
            temp_path.unlink()
            
            if result.returncode != 0:
                raise Exception(f"psql restore failed: {result.stderr}")
            
            logger.info(f"PostgreSQL database restored: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"PostgreSQL restore failed: {e}")
            return False
    
    def restore_redis_database(self, backup_info: BackupInfo, db_config: Dict[str, Any]) -> bool:
        """Restore Redis database from backup"""
        try:
            import redis
            
            backup_path = Path(backup_info.file_path)
            if not backup_path.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
            # Verify checksum
            if not self._verify_file_checksum(backup_path, backup_info.checksum):
                raise ValueError("Backup file checksum verification failed")
            
            # Load backup data
            if backup_path.suffix == ".gz":
                with gzip.open(backup_path, 'rt', encoding='utf-8') as f:
                    backup_data = json.load(f)
            else:
                with open(backup_path, 'r', encoding='utf-8') as f:
                    backup_data = json.load(f)
            
            # Connect to Redis
            r = redis.Redis(
                host=db_config["host"],
                port=db_config["port"],
                decode_responses=True
            )
            
            # Clear existing data
            r.flushdb()
            
            # Restore data
            for key, data in backup_data.items():
                if data["type"] == "string":
                    r.set(key, data["value"])
                elif data["type"] == "hash":
                    r.hmset(key, data["value"])
                elif data["type"] == "list":
                    r.lpush(key, *data["value"])
                elif data["type"] == "set":
                    r.sadd(key, *data["value"])
                elif data["type"] == "zset":
                    r.zadd(key, data["value"])
            
            logger.info(f"Redis database restored: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Redis restore failed: {e}")
            return False
    
    def _calculate_file_checksum(self, file_path: Path) -> str:
        """Calculate SHA256 checksum of file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    
    def _verify_file_checksum(self, file_path: Path, expected_checksum: str) -> bool:
        """Verify file checksum"""
        actual_checksum = self._calculate_file_checksum(file_path)
        return actual_checksum == expected_checksum
    
    def _cleanup_old_backups(self):
        """Remove old backups based on retention policy"""
        cutoff_date = datetime.now() - timedelta(days=self.config.retention_days)
        
        for backup_file in self.backup_dir.glob("backup_*"):
            if backup_file.is_file():
                file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
                if file_time < cutoff_date:
                    backup_file.unlink()
                    logger.info(f"Removed old backup: {backup_file}")
    
    def get_backup_history(self) -> List[Dict[str, Any]]:
        """Get backup history"""
        return [asdict(backup) for backup in self.backup_history]
    
    def get_backup_status(self) -> Dict[str, Any]:
        """Get backup system status"""
        total_size = sum(Path(backup.file_path).stat().st_size 
                        for backup in self.backup_history 
                        if backup.status == "completed" and Path(backup.file_path).exists())
        
        return {
            "total_backups": len(self.backup_history),
            "successful_backups": len([b for b in self.backup_history if b.status == "completed"]),
            "failed_backups": len([b for b in self.backup_history if b.status == "failed"]),
            "total_size_bytes": total_size,
            "total_size_gb": total_size / (1024**3),
            "backup_dir": str(self.backup_dir),
            "retention_days": self.config.retention_days,
            "auto_backup_enabled": self.config.auto_backup
        }

class BackupRecoveryAPI:
    """Flask API for backup and recovery management"""
    
    def __init__(self, backup_manager: DatabaseBackupManager):
        self.app = Flask(__name__)
        CORS(self.app)
        self.backup_manager = backup_manager
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.route('/api/backup/status', methods=['GET'])
        def get_backup_status():
            """Get backup system status"""
            return jsonify(self.backup_manager.get_backup_status())
        
        @self.app.route('/api/backup/history', methods=['GET'])
        def get_backup_history():
            """Get backup history"""
            return jsonify(self.backup_manager.get_backup_history())
        
        @self.app.route('/api/backup/create', methods=['POST'])
        def create_backup():
            """Create backup of all databases"""
            try:
                results = self.backup_manager.backup_all_databases()
                return jsonify({
                    "success": True,
                    "results": {name: asdict(info) for name, info in results.items()}
                })
            except Exception as e:
                return jsonify({"success": False, "error": str(e)})
        
        @self.app.route('/api/backup/restore', methods=['POST'])
        def restore_backup():
            """Restore database from backup"""
            data = request.get_json()
            backup_id = data.get('backup_id')
            database_name = data.get('database_name')
            
            try:
                # Find backup info
                backup_info = None
                for backup in self.backup_manager.backup_history:
                    if backup.backup_id == backup_id and backup.database_name == database_name:
                        backup_info = backup
                        break
                
                if not backup_info:
                    return jsonify({"success": False, "error": "Backup not found"})
                
                # Restore database
                db_config = self.backup_manager.databases.get(database_name)
                if not db_config:
                    return jsonify({"success": False, "error": "Database configuration not found"})
                
                success = False
                if db_config["type"] == "sqlite":
                    success = self.backup_manager.restore_sqlite_database(
                        backup_info, db_config["path"]
                    )
                elif db_config["type"] == "postgresql":
                    success = self.backup_manager.restore_postgresql_database(
                        backup_info, db_config
                    )
                elif db_config["type"] == "redis":
                    success = self.backup_manager.restore_redis_database(
                        backup_info, db_config
                    )
                
                return jsonify({"success": success})
                
            except Exception as e:
                return jsonify({"success": False, "error": str(e)})
    
    def run(self, host='0.0.0.0', port=8083, debug=False):
        """Run the backup API server"""
        print(f"💾 Backup & Recovery System running at: http://{host}:{port}")
        print(f"📊 Status: http://{host}:{port}/api/backup/status")
        self.app.run(host=host, port=port, debug=debug)

def schedule_backups(backup_manager: DatabaseBackupManager):
    """Schedule automatic backups"""
    def run_backup():
        logger.info("Running scheduled backup...")
        backup_manager.backup_all_databases()
    
    # Schedule daily backup at 2 AM
    schedule.every().day.at("02:00").do(run_backup)
    
    while True:
        schedule.run_pending()
        time.sleep(60)

def main():
    """Main entry point"""
    config = BackupConfig()
    backup_manager = DatabaseBackupManager(config)
    
    # Start scheduled backups in background thread
    if config.auto_backup:
        backup_thread = threading.Thread(target=schedule_backups, args=(backup_manager), daemon=True)
        backup_thread.start()
    
    # Start API server
    api = BackupRecoveryAPI(backup_manager)
    api.run()

if __name__ == "__main__":
    main() 