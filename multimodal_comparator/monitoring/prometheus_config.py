"""
Prometheus Monitoring Configuration
Comprehensive metrics collection for the Admin Training Dashboard
"""

from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest
from prometheus_client.core import REGISTRY
import time
import psutil
import threading
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

# Create custom registry for our metrics
custom_registry = CollectorRegistry()

# API Metrics
api_requests_total = Counter(
    'api_requests_total',
    'Total number of API requests',
    ['method', 'endpoint', 'status'],
    registry=custom_registry
)

api_request_duration = Histogram(
    'api_request_duration_seconds',
    'API request duration in seconds',
    ['method', 'endpoint'],
    registry=custom_registry
)

api_active_connections = Gauge(
    'api_active_connections',
    'Number of active API connections',
    registry=custom_registry
)

# Training Job Metrics
training_jobs_total = Counter(
    'training_jobs_total',
    'Total number of training jobs',
    ['status', 'model_type'],
    registry=custom_registry
)

training_job_duration = Histogram(
    'training_job_duration_seconds',
    'Training job duration in seconds',
    ['model_type'],
    registry=custom_registry
)

active_training_jobs = Gauge(
    'active_training_jobs',
    'Number of currently active training jobs',
    registry=custom_registry
)

# File Upload Metrics
file_uploads_total = Counter(
    'file_uploads_total',
    'Total number of file uploads',
    ['media_type', 'status'],
    registry=custom_registry
)

file_upload_size_bytes = Histogram(
    'file_upload_size_bytes',
    'Size of uploaded files in bytes',
    ['media_type'],
    registry=custom_registry
)

total_storage_bytes = Gauge(
    'total_storage_bytes',
    'Total storage used in bytes',
    registry=custom_registry
)

# User Metrics
active_users = Gauge(
    'active_users_total',
    'Number of active users',
    ['role', 'subscription'],
    registry=custom_registry
)

user_sessions = Gauge(
    'user_sessions_active',
    'Number of active user sessions',
    registry=custom_registry
)

# System Metrics
system_cpu_usage = Gauge(
    'system_cpu_usage_percent',
    'System CPU usage percentage',
    registry=custom_registry
)

system_memory_usage = Gauge(
    'system_memory_usage_percent',
    'System memory usage percentage',
    registry=custom_registry
)

system_disk_usage = Gauge(
    'system_disk_usage_percent',
    'System disk usage percentage',
    registry=custom_registry
)

celery_queue_size = Gauge(
    'celery_queue_size',
    'Number of tasks in Celery queue',
    ['queue_name'],
    registry=custom_registry
)

# Database Metrics
database_connections = Gauge(
    'database_connections_active',
    'Number of active database connections',
    registry=custom_registry
)

database_query_duration = Histogram(
    'database_query_duration_seconds',
    'Database query duration in seconds',
    ['operation'],
    registry=custom_registry
)

# Security Metrics
security_events_total = Counter(
    'security_events_total',
    'Total number of security events',
    ['event_type', 'severity'],
    registry=custom_registry
)

failed_login_attempts = Counter(
    'failed_login_attempts_total',
    'Total number of failed login attempts',
    ['reason'],
    registry=custom_registry
)

rate_limit_hits = Counter(
    'rate_limit_hits_total',
    'Total number of rate limit hits',
    ['endpoint'],
    registry=custom_registry
)

class MetricsCollector:
    """Collects and updates system metrics"""
    
    def __init__(self):
        self.running = False
        self.thread = None
    
    def start(self):
        """Start metrics collection"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._collect_system_metrics, daemon=True)
            self.thread.start()
            logger.info("Metrics collection started")
    
    def stop(self):
        """Stop metrics collection"""
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("Metrics collection stopped")
    
    def _collect_system_metrics(self):
        """Collect system metrics periodically"""
        while self.running:
            try:
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                system_cpu_usage.set(cpu_percent)
                
                # Memory usage
                memory = psutil.virtual_memory()
                system_memory_usage.set(memory.percent)
                
                # Disk usage
                disk = psutil.disk_usage('/')
                disk_percent = (disk.used / disk.total) * 100
                system_disk_usage.set(disk_percent)
                
                # Sleep for 10 seconds before next collection
                time.sleep(10)
                
            except Exception as e:
                logger.error(f"Error collecting system metrics: {e}")
                time.sleep(10)
    
    def update_storage_metrics(self, total_bytes: int):
        """Update storage metrics"""
        total_storage_bytes.set(total_bytes)
    
    def update_celery_metrics(self, queue_sizes: Dict[str, int]):
        """Update Celery queue metrics"""
        for queue_name, size in queue_sizes.items():
            celery_queue_size.labels(queue_name=queue_name).set(size)
    
    def record_api_request(self, method: str, endpoint: str, status: int, duration: float):
        """Record API request metrics"""
        api_requests_total.labels(method=method, endpoint=endpoint, status=str(status)).inc()
        api_request_duration.labels(method=method, endpoint=endpoint).observe(duration)
    
    def record_training_job(self, model_type: str, status: str, duration: float = None):
        """Record training job metrics"""
        training_jobs_total.labels(status=status, model_type=model_type).inc()
        if duration is not None:
            training_job_duration.labels(model_type=model_type).observe(duration)
    
    def record_file_upload(self, media_type: str, status: str, size_bytes: int):
        """Record file upload metrics"""
        file_uploads_total.labels(media_type=media_type, status=status).inc()
        if status == 'success':
            file_upload_size_bytes.labels(media_type=media_type).observe(size_bytes)
    
    def record_security_event(self, event_type: str, severity: str):
        """Record security event"""
        security_events_total.labels(event_type=event_type, severity=severity).inc()
    
    def record_failed_login(self, reason: str):
        """Record failed login attempt"""
        failed_login_attempts.labels(reason=reason).inc()
    
    def record_rate_limit_hit(self, endpoint: str):
        """Record rate limit hit"""
        rate_limit_hits.labels(endpoint=endpoint).inc()

# Global metrics collector instance
metrics_collector = MetricsCollector()

def get_metrics() -> str:
    """Get Prometheus metrics in text format"""
    return generate_latest(custom_registry).decode('utf-8')

def start_metrics_collection():
    """Start metrics collection"""
    metrics_collector.start()

def stop_metrics_collection():
    """Stop metrics collection"""
    metrics_collector.stop()