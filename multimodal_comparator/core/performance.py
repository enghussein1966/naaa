"""
Performance Monitoring and Optimization System
Provides comprehensive performance tracking, bottleneck detection, and automatic optimization
"""

import time
import psutil
import threading
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict, deque
import asyncio
from contextlib import asynccontextmanager
import functools

from core.config import get_config
from core.logging import get_logger

logger = get_logger(__name__)
config = get_config()

@dataclass
class PerformanceMetric:
    """Performance metric data structure"""
    name: str
    value: float
    unit: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    tags: Dict[str, str] = field(default_factory=dict)

@dataclass
class OperationStats:
    """Statistics for a specific operation"""
    operation_name: str
    total_calls: int = 0
    total_time: float = 0.0
    min_time: float = float('inf')
    max_time: float = 0.0
    error_count: int = 0
    last_called: Optional[datetime] = None
    
    @property
    def avg_time(self) -> float:
        return self.total_time / self.total_calls if self.total_calls > 0 else 0.0
    
    @property
    def success_rate(self) -> float:
        return (self.total_calls - self.error_count) / self.total_calls if self.total_calls > 0 else 0.0

class PerformanceMonitor:
    """Comprehensive performance monitoring system"""
    
    def __init__(self, history_size: int = 1000):
        self.history_size = history_size
        self._metrics_history: deque = deque(maxlen=history_size)
        self._operation_stats: Dict[str, OperationStats] = {}
        self._system_metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        self._lock = threading.RLock()
        self._monitoring_active = False
        self._monitoring_thread: Optional[threading.Thread] = None
        
        # Performance thresholds
        self.thresholds = {
            "cpu_usage_warning": 80.0,
            "memory_usage_warning": 80.0,
            "operation_time_warning": 5.0,  # seconds
            "error_rate_warning": 0.1  # 10%
        }
    
    def start_monitoring(self, interval: float = 1.0):
        """Start system metrics monitoring"""
        if self._monitoring_active:
            return
        
        self._monitoring_active = True
        self._monitoring_thread = threading.Thread(
            target=self._monitor_system_metrics,
            args=(interval,),
            daemon=True
        )
        self._monitoring_thread.start()
        logger.info("Performance monitoring started")
    
    def stop_monitoring(self):
        """Stop system metrics monitoring"""
        self._monitoring_active = False
        if self._monitoring_thread:
            self._monitoring_thread.join(timeout=5.0)
        logger.info("Performance monitoring stopped")
    
    def _monitor_system_metrics(self, interval: float):
        """Monitor system metrics in background thread"""
        while self._monitoring_active:
            try:
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=0.1)
                self.record_metric("system.cpu.usage", cpu_percent, "percent")
                
                # Memory usage
                memory = psutil.virtual_memory()
                self.record_metric("system.memory.usage", memory.percent, "percent")
                self.record_metric("system.memory.available", memory.available, "bytes")
                
                # Disk usage
                disk = psutil.disk_usage(config.base_dir)
                disk_percent = (disk.used / disk.total) * 100
                self.record_metric("system.disk.usage", disk_percent, "percent")
                
                # Process-specific metrics
                process = psutil.Process()
                self.record_metric("process.memory.rss", process.memory_info().rss, "bytes")
                self.record_metric("process.cpu.percent", process.cpu_percent(), "percent")
                self.record_metric("process.threads", process.num_threads(), "count")
                
                # Check thresholds and log warnings
                self._check_thresholds(cpu_percent, memory.percent)
                
                time.sleep(interval)
                
            except Exception as e:
                logger.error(f"Error monitoring system metrics: {e}")
                time.sleep(interval)
    
    def _check_thresholds(self, cpu_percent: float, memory_percent: float):
        """Check performance thresholds and log warnings"""
        if cpu_percent > self.thresholds["cpu_usage_warning"]:
            logger.warning(f"High CPU usage: {cpu_percent:.1f}%")
        
        if memory_percent > self.thresholds["memory_usage_warning"]:
            logger.warning(f"High memory usage: {memory_percent:.1f}%")
    
    def record_metric(self, name: str, value: float, unit: str, tags: Optional[Dict[str, str]] = None):
        """Record a performance metric"""
        with self._lock:
            metric = PerformanceMetric(
                name=name,
                value=value,
                unit=unit,
                tags=tags or {}
            )
            self._metrics_history.append(metric)
            
            # Store in system metrics for quick access
            self._system_metrics[name].append({
                "value": value,
                "timestamp": metric.timestamp
            })
    
    def record_operation(self, operation_name: str, duration: float, success: bool = True):
        """Record operation performance"""
        with self._lock:
            if operation_name not in self._operation_stats:
                self._operation_stats[operation_name] = OperationStats(operation_name)
            
            stats = self._operation_stats[operation_name]
            stats.total_calls += 1
            stats.total_time += duration
            stats.min_time = min(stats.min_time, duration)
            stats.max_time = max(stats.max_time, duration)
            stats.last_called = datetime.utcnow()
            
            if not success:
                stats.error_count += 1
            
            # Check for slow operations
            if duration > self.thresholds["operation_time_warning"]:
                logger.warning(f"Slow operation '{operation_name}': {duration:.2f}s")
            
            # Check error rate
            if stats.success_rate < (1 - self.thresholds["error_rate_warning"]):
                logger.warning(f"High error rate for '{operation_name}': {(1-stats.success_rate)*100:.1f}%")
    
    def get_operation_stats(self, operation_name: Optional[str] = None) -> Dict[str, OperationStats]:
        """Get operation statistics"""
        with self._lock:
            if operation_name:
                return {operation_name: self._operation_stats.get(operation_name)}
            return self._operation_stats.copy()
    
    def get_system_metrics(self, metric_name: Optional[str] = None, minutes: int = 10) -> Dict[str, List[Dict]]:
        """Get system metrics history"""
        with self._lock:
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            
            result = {}
            metrics_to_check = [metric_name] if metric_name else self._system_metrics.keys()
            
            for name in metrics_to_check:
                if name in self._system_metrics:
                    recent_metrics = [
                        m for m in self._system_metrics[name]
                        if m["timestamp"] > cutoff_time
                    ]
                    result[name] = recent_metrics
            
            return result
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        with self._lock:
            # Current system status
            current_metrics = {}
            for name, metrics in self._system_metrics.items():
                if metrics:
                    current_metrics[name] = metrics[-1]["value"]
            
            # Operation performance
            operation_summary = {}
            for name, stats in self._operation_stats.items():
                operation_summary[name] = {
                    "total_calls": stats.total_calls,
                    "avg_time": stats.avg_time,
                    "min_time": stats.min_time,
                    "max_time": stats.max_time,
                    "success_rate": stats.success_rate,
                    "last_called": stats.last_called.isoformat() if stats.last_called else None
                }
            
            # Performance alerts
            alerts = self._generate_alerts()
            
            return {
                "current_metrics": current_metrics,
                "operation_stats": operation_summary,
                "alerts": alerts,
                "monitoring_active": self._monitoring_active,
                "total_metrics_collected": len(self._metrics_history)
            }
    
    def _generate_alerts(self) -> List[Dict[str, Any]]:
        """Generate performance alerts"""
        alerts = []
        
        # Check current system metrics
        for name, metrics in self._system_metrics.items():
            if not metrics:
                continue
            
            current_value = metrics[-1]["value"]
            
            if "cpu" in name and current_value > self.thresholds["cpu_usage_warning"]:
                alerts.append({
                    "type": "warning",
                    "metric": name,
                    "message": f"High CPU usage: {current_value:.1f}%",
                    "value": current_value,
                    "threshold": self.thresholds["cpu_usage_warning"]
                })
            
            if "memory" in name and "percent" in name and current_value > self.thresholds["memory_usage_warning"]:
                alerts.append({
                    "type": "warning",
                    "metric": name,
                    "message": f"High memory usage: {current_value:.1f}%",
                    "value": current_value,
                    "threshold": self.thresholds["memory_usage_warning"]
                })
        
        # Check operation performance
        for name, stats in self._operation_stats.items():
            if stats.success_rate < (1 - self.thresholds["error_rate_warning"]):
                alerts.append({
                    "type": "error",
                    "operation": name,
                    "message": f"High error rate: {(1-stats.success_rate)*100:.1f}%",
                    "error_rate": 1 - stats.success_rate,
                    "threshold": self.thresholds["error_rate_warning"]
                })
        
        return alerts

# Performance measurement decorators
def measure_performance(operation_name: Optional[str] = None):
    """Decorator to measure function performance"""
    def decorator(func):
        name = operation_name or f"{func.__module__}.{func.__name__}"
        
        if asyncio.iscoroutinefunction(func):
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                start_time = time.time()
                success = True
                try:
                    result = await func(*args, **kwargs)
                    return result
                except Exception as e:
                    success = False
                    raise
                finally:
                    duration = time.time() - start_time
                    performance_monitor.record_operation(name, duration, success)
            return async_wrapper
        else:
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                start_time = time.time()
                success = True
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    success = False
                    raise
                finally:
                    duration = time.time() - start_time
                    performance_monitor.record_operation(name, duration, success)
            return sync_wrapper
    
    return decorator

@asynccontextmanager
async def performance_context(operation_name: str):
    """Async context manager for measuring performance"""
    start_time = time.time()
    success = True
    try:
        yield
    except Exception as e:
        success = False
        raise
    finally:
        duration = time.time() - start_time
        performance_monitor.record_operation(operation_name, duration, success)

class PerformanceOptimizer:
    """Automatic performance optimization system"""
    
    def __init__(self, monitor: PerformanceMonitor):
        self.monitor = monitor
        self.optimizations_applied = []
    
    def analyze_and_optimize(self) -> List[str]:
        """Analyze performance and apply optimizations"""
        optimizations = []
        
        # Get current performance data
        summary = self.monitor.get_performance_summary()
        current_metrics = summary["current_metrics"]
        operation_stats = summary["operation_stats"]
        
        # Memory optimization
        memory_usage = current_metrics.get("system.memory.usage", 0)
        if memory_usage > 85:
            optimizations.extend(self._optimize_memory())
        
        # CPU optimization
        cpu_usage = current_metrics.get("system.cpu.usage", 0)
        if cpu_usage > 85:
            optimizations.extend(self._optimize_cpu())
        
        # Operation optimization
        for op_name, stats in operation_stats.items():
            if stats["avg_time"] > 2.0:  # Operations taking more than 2 seconds
                optimizations.extend(self._optimize_operation(op_name, stats))
        
        self.optimizations_applied.extend(optimizations)
        return optimizations
    
    def _optimize_memory(self) -> List[str]:
        """Apply memory optimizations"""
        optimizations = []
        
        # Trigger garbage collection
        import gc
        collected = gc.collect()
        if collected > 0:
            optimizations.append(f"Garbage collection freed {collected} objects")
        
        # Clear cache if memory usage is high
        from core.cache import get_cache_manager
        cache_manager = get_cache_manager()
        stats = cache_manager.get_stats()
        
        if any(backend.get("size", 0) > 500 for backend in stats["backends"].values()):
            # Clear memory cache to free up RAM
            asyncio.create_task(cache_manager._backends["memory"].clear())
            optimizations.append("Cleared memory cache to free RAM")
        
        return optimizations
    
    def _optimize_cpu(self) -> List[str]:
        """Apply CPU optimizations"""
        optimizations = []
        
        # Reduce concurrent job limit
        if config.media.max_concurrent_jobs > 1:
            config.media.max_concurrent_jobs = max(1, config.media.max_concurrent_jobs - 1)
            optimizations.append(f"Reduced concurrent jobs to {config.media.max_concurrent_jobs}")
        
        return optimizations
    
    def _optimize_operation(self, operation_name: str, stats: Dict[str, Any]) -> List[str]:
        """Optimize specific slow operations"""
        optimizations = []
        
        # For image processing operations, suggest using faster algorithms
        if "image" in operation_name.lower() and stats["avg_time"] > 1.0:
            optimizations.append(f"Consider using faster algorithm for {operation_name}")
        
        # For comparison operations, suggest caching
        if "compare" in operation_name.lower():
            optimizations.append(f"Enable result caching for {operation_name}")
        
        return optimizations

# Global performance monitor instance
performance_monitor = PerformanceMonitor()
performance_optimizer = PerformanceOptimizer(performance_monitor)

# Convenience functions
def start_performance_monitoring(interval: float = 1.0):
    """Start performance monitoring"""
    performance_monitor.start_monitoring(interval)

def stop_performance_monitoring():
    """Stop performance monitoring"""
    performance_monitor.stop_monitoring()

def get_performance_stats() -> Dict[str, Any]:
    """Get performance statistics"""
    return performance_monitor.get_performance_summary()

def optimize_performance() -> List[str]:
    """Run performance optimization"""
    return performance_optimizer.analyze_and_optimize()

# Auto-start monitoring if enabled in config
if config.debug:
    start_performance_monitoring()