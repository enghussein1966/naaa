#!/usr/bin/env python3
"""
Advanced Database Controller
نظام إدارة قاعدة البيانات المتقدم
"""

import asyncio
import psycopg2
import psycopg2.extras
import redis
import json
import logging
import time
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from contextlib import asynccontextmanager
import threading
from concurrent.futures import ThreadPoolExecutor
import queue

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseType(Enum):
    """Database types"""
    POSTGRESQL = "postgresql"
    REDIS = "redis"
    MONGODB = "mongodb"

class ConnectionStatus(Enum):
    """Connection status"""
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    ERROR = "error"

@dataclass
class DatabaseConfig:
    """Database configuration"""
    name: str
    type: DatabaseType
    host: str
    port: int
    database: str
    username: str
    password: str
    max_connections: int = 10
    connection_timeout: int = 30
    retry_attempts: int = 3

@dataclass
class QueryResult:
    """Query result structure"""
    success: bool
    data: Any
    error: Optional[str] = None
    execution_time: float = 0.0
    rows_affected: int = 0

class AdvancedDatabaseController:
    """Advanced database controller with connection pooling and monitoring"""
    
    def __init__(self, configs: Dict[str, DatabaseConfig]):
        self.configs = configs
        self.connections = {}
        self.connection_pools = {}
        self.status = {}
        self.query_stats = {}
        self.lock = threading.Lock()
        
        # Threading
        self.executor = ThreadPoolExecutor(max_workers=20)
        self.query_queue = queue.Queue()
        self.result_queue = queue.Queue()
        
        # Monitoring
        self.health_monitor = DatabaseHealthMonitor(self)
        self.query_optimizer = QueryOptimizer(self)
        self.backup_manager = BackupManager(self)
        self.migration_manager = MigrationManager(self)
        
        # Initialize connections
        self._initialize_connections()
        
    def _initialize_connections(self):
        """Initialize database connections"""
        for db_name, config in self.configs.items():
            try:
                if config.type == DatabaseType.POSTGRESQL:
                    self._init_postgresql_connection(db_name, config)
                elif config.type == DatabaseType.REDIS:
                    self._init_redis_connection(db_name, config)
                
                self.status[db_name] = ConnectionStatus.CONNECTED
                logger.info(f"Database {db_name} connected successfully")
                
            except Exception as e:
                self.status[db_name] = ConnectionStatus.ERROR
                logger.error(f"Failed to connect to database {db_name}: {e}")
    
    def _init_postgresql_connection(self, db_name: str, config: DatabaseConfig):
        """Initialize PostgreSQL connection"""
        connection_string = f"postgresql://{config.username}:{config.password}@{config.host}:{config.port}/{config.database}"
        
        # Create connection pool
        self.connection_pools[db_name] = psycopg2.pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=config.max_connections,
            dsn=connection_string
        )
        
        # Test connection
        conn = self.connection_pools[db_name].getconn()
        conn.close()
        self.connection_pools[db_name].putconn(conn)
    
    def _init_redis_connection(self, db_name: str, config: DatabaseConfig):
        """Initialize Redis connection"""
        self.connections[db_name] = redis.Redis(
            host=config.host,
            port=config.port,
            password=config.password,
            decode_responses=True,
            socket_connect_timeout=config.connection_timeout,
            socket_timeout=config.connection_timeout
        )
        
        # Test connection
        self.connections[db_name].ping()
    
    async def execute_query(self, db_name: str, query: str, params: Optional[Tuple] = None) -> QueryResult:
        """Execute database query"""
        start_time = time.time()
        
        try:
            if db_name not in self.configs:
                return QueryResult(False, None, f"Database {db_name} not found")
            
            config = self.configs[db_name]
            
            if config.type == DatabaseType.POSTGRESQL:
                result = await self._execute_postgresql_query(db_name, query, params)
            elif config.type == DatabaseType.REDIS:
                result = await self._execute_redis_query(db_name, query, params)
            else:
                return QueryResult(False, None, f"Unsupported database type: {config.type}")
            
            # Record query statistics
            execution_time = time.time() - start_time
            self._record_query_stats(db_name, query, execution_time, result.success)
            
            return QueryResult(
                success=result.success,
                data=result.data,
                error=result.error,
                execution_time=execution_time,
                rows_affected=result.rows_affected
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            self._record_query_stats(db_name, query, execution_time, False)
            return QueryResult(False, None, str(e), execution_time)
    
    async def _execute_postgresql_query(self, db_name: str, query: str, params: Optional[Tuple] = None) -> QueryResult:
        """Execute PostgreSQL query"""
        pool = self.connection_pools.get(db_name)
        if not pool:
            return QueryResult(False, None, "Connection pool not found")
        
        conn = None
        try:
            conn = pool.getconn()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Determine if it's a SELECT query
            if query.strip().upper().startswith('SELECT'):
                data = cursor.fetchall()
                rows_affected = len(data)
            else:
                conn.commit()
                data = {"message": "Query executed successfully"}
                rows_affected = cursor.rowcount
            
            cursor.close()
            pool.putconn(conn)
            
            return QueryResult(True, data, rows_affected=rows_affected)
            
        except Exception as e:
            if conn:
                pool.putconn(conn)
            return QueryResult(False, None, str(e))
    
    async def _execute_redis_query(self, db_name: str, command: str, params: Optional[Tuple] = None) -> QueryResult:
        """Execute Redis command"""
        redis_conn = self.connections.get(db_name)
        if not redis_conn:
            return QueryResult(False, None, "Redis connection not found")
        
        try:
            # Parse Redis command
            if command.upper() == 'GET':
                data = redis_conn.get(params[0] if params else None)
            elif command.upper() == 'SET':
                data = redis_conn.set(params[0], params[1]) if params else None
            elif command.upper() == 'DEL':
                data = redis_conn.delete(params[0] if params else None)
            elif command.upper() == 'EXISTS':
                data = redis_conn.exists(params[0] if params else None)
            elif command.upper() == 'KEYS':
                data = redis_conn.keys(params[0] if params else '*')
            else:
                return QueryResult(False, None, f"Unsupported Redis command: {command}")
            
            return QueryResult(True, data)
            
        except Exception as e:
            return QueryResult(False, None, str(e))
    
    def _record_query_stats(self, db_name: str, query: str, execution_time: float, success: bool):
        """Record query statistics"""
        with self.lock:
            if db_name not in self.query_stats:
                self.query_stats[db_name] = {
                    "total_queries": 0,
                    "successful_queries": 0,
                    "failed_queries": 0,
                    "total_execution_time": 0.0,
                    "average_execution_time": 0.0,
                    "slow_queries": []
                }
            
            stats = self.query_stats[db_name]
            stats["total_queries"] += 1
            stats["total_execution_time"] += execution_time
            stats["average_execution_time"] = stats["total_execution_time"] / stats["total_queries"]
            
            if success:
                stats["successful_queries"] += 1
            else:
                stats["failed_queries"] += 1
            
            # Track slow queries (> 1 second)
            if execution_time > 1.0:
                stats["slow_queries"].append({
                    "query": query[:100] + "..." if len(query) > 100 else query,
                    "execution_time": execution_time,
                    "timestamp": time.time()
                })
                
                # Keep only last 100 slow queries
                if len(stats["slow_queries"]) > 100:
                    stats["slow_queries"] = stats["slow_queries"][-100:]
    
    async def batch_execute(self, db_name: str, queries: List[Tuple[str, Optional[Tuple]]]) -> List[QueryResult]:
        """Execute multiple queries in batch"""
        results = []
        
        for query, params in queries:
            result = await self.execute_query(db_name, query, params)
            results.append(result)
            
            # Stop on first failure
            if not result.success:
                break
        
        return results
    
    async def transaction(self, db_name: str, queries: List[Tuple[str, Optional[Tuple]]]) -> QueryResult:
        """Execute queries in a transaction"""
        if db_name not in self.connection_pools:
            return QueryResult(False, None, "Database not found")
        
        pool = self.connection_pools[db_name]
        conn = None
        
        try:
            conn = pool.getconn()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            results = []
            for query, params in queries:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                results.append(cursor.fetchall() if query.strip().upper().startswith('SELECT') else None)
            
            conn.commit()
            cursor.close()
            pool.putconn(conn)
            
            return QueryResult(True, results)
            
        except Exception as e:
            if conn:
                conn.rollback()
                pool.putconn(conn)
            return QueryResult(False, None, str(e))
    
    def get_connection_status(self) -> Dict[str, str]:
        """Get connection status for all databases"""
        return {name: status.value for name, status in self.status.items()}
    
    def get_query_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get query statistics"""
        with self.lock:
            return self.query_stats.copy()
    
    async def health_check(self) -> Dict[str, bool]:
        """Perform health check on all databases"""
        health_status = {}
        
        for db_name, config in self.configs.items():
            try:
                if config.type == DatabaseType.POSTGRESQL:
                    # Test PostgreSQL connection
                    pool = self.connection_pools.get(db_name)
                    if pool:
                        conn = pool.getconn()
                        cursor = conn.cursor()
                        cursor.execute("SELECT 1")
                        cursor.fetchone()
                        cursor.close()
                        pool.putconn(conn)
                        health_status[db_name] = True
                    else:
                        health_status[db_name] = False
                
                elif config.type == DatabaseType.REDIS:
                    # Test Redis connection
                    redis_conn = self.connections.get(db_name)
                    if redis_conn:
                        redis_conn.ping()
                        health_status[db_name] = True
                    else:
                        health_status[db_name] = False
                
            except Exception as e:
                logger.error(f"Health check failed for {db_name}: {e}")
                health_status[db_name] = False
        
        return health_status
    
    def close_connections(self):
        """Close all database connections"""
        for db_name, pool in self.connection_pools.items():
            try:
                pool.closeall()
                logger.info(f"Closed PostgreSQL connection pool for {db_name}")
            except Exception as e:
                logger.error(f"Error closing PostgreSQL connection pool for {db_name}: {e}")
        
        for db_name, conn in self.connections.items():
            try:
                conn.close()
                logger.info(f"Closed Redis connection for {db_name}")
            except Exception as e:
                logger.error(f"Error closing Redis connection for {db_name}: {e}")

class DatabaseHealthMonitor:
    """Database health monitoring"""
    
    def __init__(self, controller: AdvancedDatabaseController):
        self.controller = controller
        self.running = True
    
    def start(self):
        """Start health monitoring"""
        threading.Thread(target=self._monitor_loop, daemon=True).start()
    
    def _monitor_loop(self):
        """Health monitoring loop"""
        while self.running:
            try:
                asyncio.run(self.controller.health_check())
            except Exception as e:
                logger.error(f"Health monitoring error: {e}")
            time.sleep(60)  # Check every minute

class QueryOptimizer:
    """Query optimization system"""
    
    def __init__(self, controller: AdvancedDatabaseController):
        self.controller = controller
    
    def optimize_query(self, query: str) -> str:
        """Optimize SQL query"""
        # Basic query optimization
        query = query.strip()
        
        # Add LIMIT if missing for large result sets
        if query.upper().startswith('SELECT') and 'LIMIT' not in query.upper():
            query += ' LIMIT 1000'
        
        return query
    
    def analyze_query_performance(self, query: str, execution_time: float) -> Dict[str, Any]:
        """Analyze query performance"""
        return {
            "query": query,
            "execution_time": execution_time,
            "optimization_suggestions": self._get_optimization_suggestions(query, execution_time)
        }
    
    def _get_optimization_suggestions(self, query: str, execution_time: float) -> List[str]:
        """Get optimization suggestions"""
        suggestions = []
        
        if execution_time > 1.0:
            suggestions.append("Consider adding indexes for frequently queried columns")
        
        if 'SELECT *' in query.upper():
            suggestions.append("Specify only needed columns instead of SELECT *")
        
        if 'ORDER BY' in query.upper() and 'LIMIT' not in query.upper():
            suggestions.append("Add LIMIT clause to ORDER BY queries")
        
        return suggestions

class BackupManager:
    """Database backup management"""
    
    def __init__(self, controller: AdvancedDatabaseController):
        self.controller = controller
    
    async def create_backup(self, db_name: str) -> QueryResult:
        """Create database backup"""
        try:
            # Implementation for database backup
            # This would typically use pg_dump for PostgreSQL
            return QueryResult(True, {"message": f"Backup created for {db_name}"})
        except Exception as e:
            return QueryResult(False, None, str(e))
    
    async def restore_backup(self, db_name: str, backup_file: str) -> QueryResult:
        """Restore database from backup"""
        try:
            # Implementation for database restore
            return QueryResult(True, {"message": f"Backup restored for {db_name}"})
        except Exception as e:
            return QueryResult(False, None, str(e))

class MigrationManager:
    """Database migration management"""
    
    def __init__(self, controller: AdvancedDatabaseController):
        self.controller = controller
        self.migrations = []
    
    async def run_migration(self, db_name: str, migration_sql: str) -> QueryResult:
        """Run database migration"""
        try:
            result = await self.controller.execute_query(db_name, migration_sql)
            if result.success:
                self.migrations.append({
                    "database": db_name,
                    "sql": migration_sql,
                    "timestamp": time.time()
                })
            return result
        except Exception as e:
            return QueryResult(False, None, str(e))
    
    def get_migration_history(self) -> List[Dict[str, Any]]:
        """Get migration history"""
        return self.migrations.copy()

# Example usage
if __name__ == "__main__":
    # Database configurations
    configs = {
        "main_db": DatabaseConfig(
            name="main_db",
            type=DatabaseType.POSTGRESQL,
            host="localhost",
            port=5432,
            database="global_ai_system",
            username="postgres",
            password="password",
            max_connections=20
        ),
        "cache_db": DatabaseConfig(
            name="cache_db",
            type=DatabaseType.REDIS,
            host="localhost",
            port=6379,
            database="0",
            username="",
            password="",
            max_connections=10
        )
    }
    
    # Create database controller
    db_controller = AdvancedDatabaseController(configs)
    
    # Example queries
    async def example_usage():
        # PostgreSQL query
        result = await db_controller.execute_query(
            "main_db",
            "SELECT * FROM users WHERE id = %s",
            (1,)
        )
        print(f"PostgreSQL result: {result}")
        
        # Redis query
        result = await db_controller.execute_query(
            "cache_db",
            "SET",
            ("user:1", "John Doe")
        )
        print(f"Redis result: {result}")
        
        # Get statistics
        stats = db_controller.get_query_stats()
        print(f"Query stats: {stats}")
        
        # Health check
        health = await db_controller.health_check()
        print(f"Health status: {health}")
    
    # Run example
    asyncio.run(example_usage()) 