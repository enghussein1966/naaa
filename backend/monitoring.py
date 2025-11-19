"""
Performance monitoring system for Medical AI System
"""
from prometheus_client import (
    Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
)
import time
import psutil
from .logging_config import logger


# Request metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

REQUEST_IN_PROGRESS = Gauge(
    'http_requests_in_progress',
    'Number of HTTP requests in progress'
)

# Model inference metrics
MODEL_INFERENCE_COUNT = Counter(
    'model_inference_total',
    'Total model inferences',
    ['model_name']
)

MODEL_INFERENCE_DURATION = Histogram(
    'model_inference_duration_seconds',
    'Model inference duration in seconds',
    ['model_name']
)

MODEL_INFERENCE_CONFIDENCE = Histogram(
    'model_inference_confidence',
    'Model inference confidence score',
    ['model_name'],
    buckets=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
)

# System metrics
CPU_USAGE = Gauge('cpu_usage_percent', 'CPU usage percentage')
MEMORY_USAGE = Gauge('memory_usage_bytes', 'Memory usage in bytes')
DISK_USAGE = Gauge('disk_usage_percent', 'Disk usage percentage')

# Database metrics
DATABASE_CONNECTIONS = Gauge(
    'database_connections',
    'Number of active database connections'
)

DATABASE_QUERIES = Counter(
    'database_queries_total',
    'Total database queries',
    ['query_type']
)

DATABASE_QUERY_DURATION = Histogram(
    'database_query_duration_seconds',
    'Database query duration in seconds',
    ['query_type']
)

# Task queue metrics
TASK_QUEUE_SIZE = Gauge(
    'task_queue_size',
    'Number of tasks in queue',
    ['queue_name']
)

TASK_PROCESSING_DURATION = Histogram(
    'task_processing_duration_seconds',
    'Task processing duration in seconds',
    ['task_type']
)


class PerformanceMonitor:
    """Performance monitoring system"""
    
    def __init__(self):
        """Initialize performance monitor"""
        self.start_time = time.time()
        self._update_system_metrics()
    
    def _update_system_metrics(self):
        """Update system metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            CPU_USAGE.set(cpu_percent)
            
            # Memory usage
            memory = psutil.virtual_memory()
            MEMORY_USAGE.set(memory.used)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            DISK_USAGE.set(disk_percent)
            
        except Exception as e:
            logger.error(f"Error updating system metrics: {e}")
    
    def record_request(
        self, 
        method: str, 
        endpoint: str, 
        status: int, 
        duration: float
    ):
        """
        Record HTTP request metrics
        
        Args:
            method: HTTP method
            endpoint: Request endpoint
            status: HTTP status code
            duration: Request duration in seconds
        """
        REQUEST_COUNT.labels(
            method=method, endpoint=endpoint, status=status
        ).inc()
        REQUEST_DURATION.labels(
            method=method, endpoint=endpoint
        ).observe(duration)
    
    def record_model_inference(
        self,
        model_name: str,
        duration: float,
        confidence: float,
        input_size: int
    ):
        """
        Record model inference metrics
        
        Args:
            model_name: Name of the model
            duration: Inference duration in seconds
            confidence: Confidence score (0-1)
            input_size: Size of input data
        """
        MODEL_INFERENCE_COUNT.labels(model_name=model_name).inc()
        MODEL_INFERENCE_DURATION.labels(
            model_name=model_name
        ).observe(duration)
        MODEL_INFERENCE_CONFIDENCE.labels(
            model_name=model_name
        ).observe(confidence)
    
    def record_database_query(
        self,
        query_type: str,
        duration: float
    ):
        """
        Record database query metrics
        
        Args:
            query_type: Type of database query
            duration: Query duration in seconds
        """
        DATABASE_QUERIES.labels(query_type=query_type).inc()
        DATABASE_QUERY_DURATION.labels(
            query_type=query_type
        ).observe(duration)
    
    def record_task_processing(
        self,
        task_type: str,
        duration: float
    ):
        """
        Record task processing metrics
        
        Args:
            task_type: Type of task
            duration: Processing duration in seconds
        """
        TASK_PROCESSING_DURATION.labels(
            task_type=task_type
        ).observe(duration)
    
    def update_task_queue_size(self, queue_name: str, size: int):
        """
        Update task queue size metric
        
        Args:
            queue_name: Name of the queue
            size: Current queue size
        """
        TASK_QUEUE_SIZE.labels(queue_name=queue_name).set(size)
    
    def update_database_connections(self, count: int):
        """
        Update database connection count
        
        Args:
            count: Number of active connections
        """
        DATABASE_CONNECTIONS.set(count)
    
    def get_metrics(self) -> bytes:
        """
        Get current metrics in Prometheus format
        
        Returns:
            Metrics in Prometheus text format
        """
        self._update_system_metrics()
        return generate_latest()
    
    def get_metrics_content_type(self) -> str:
        """
        Get the content type for Prometheus metrics
        
        Returns:
            Content type string
        """
        return CONTENT_TYPE_LATEST


# Global performance monitor instance
performance_monitor = PerformanceMonitor()


class RequestMonitor:
    """Context manager for monitoring HTTP requests"""
    
    def __init__(self, method: str, endpoint: str):
        """
        Initialize request monitor
        
        Args:
            method: HTTP method
            endpoint: Request endpoint
        """
        self.method = method
        self.endpoint = endpoint
        self.start_time = None
    
    def __enter__(self):
        """Start monitoring request"""
        self.start_time = time.time()
        REQUEST_IN_PROGRESS.inc()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Finish monitoring request"""
        duration = time.time() - self.start_time
        status = 500 if exc_type else 200
        
        performance_monitor.record_request(
            method=self.method,
            endpoint=self.endpoint,
            status=status,
            duration=duration
        )
        
        REQUEST_IN_PROGRESS.dec()


def monitor_model_inference(model_name: str):
    """Decorator to monitor model inference"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                
                # Extract confidence from result if available
                confidence = 0.0
                if isinstance(result, dict):
                    confidence = result.get('confidence', 0.0)
                    if isinstance(confidence, str):
                        try:
                            confidence = float(confidence)
                        except ValueError:
                            confidence = 0.0
                
                duration = time.time() - start_time
                performance_monitor.record_model_inference(
                    model_name=model_name,
                    duration=duration,
                    confidence=confidence,
                    input_size=len(str(args))  # Approximate input size
                )
                
                return result
            except Exception:
                duration = time.time() - start_time
                performance_monitor.record_model_inference(
                    model_name=model_name,
                    duration=duration,
                    confidence=0.0,
                    input_size=len(str(args))
                )
                raise
        return wrapper
    return decorator