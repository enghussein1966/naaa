"""
Celery tasks for monitoring and maintenance operations.
Handles system monitoring, job cleanup, and health checks.
"""

import os
import psutil
import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta

from training.celery_app import celery_app, DatabaseTask
from database.models import TrainingJob, AuditLog, SystemConfig, JobStatus

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.monitoring_tasks.update_system_metrics')
def update_system_metrics(self) -> Dict[str, Any]:
    """
    Collect and update system metrics for monitoring.
    
    Returns:
        Dict with current system metrics
    """
    try:
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available_gb = memory.available / (1024**3)
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        disk_free_gb = disk.free / (1024**3)
        
        # GPU metrics (if available)
        gpu_metrics = _get_gpu_metrics()
        
        # Training job metrics
        active_jobs = self.db.query(TrainingJob).filter(
            TrainingJob.status.in_([JobStatus.RUNNING.value, JobStatus.PENDING.value])
        ).count()
        
        queued_jobs = self.db.query(TrainingJob).filter(
            TrainingJob.status == JobStatus.PENDING.value
        ).count()
        
        completed_jobs_today = self.db.query(TrainingJob).filter(
            TrainingJob.status == JobStatus.COMPLETED.value,
            TrainingJob.finished_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
        ).count()
        
        failed_jobs_today = self.db.query(TrainingJob).filter(
            TrainingJob.status == JobStatus.FAILED.value,
            TrainingJob.finished_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
        ).count()
        
        metrics = {
            'timestamp': datetime.utcnow().isoformat(),
            'system': {
                'cpu_percent': cpu_percent,
                'cpu_count': cpu_count,
                'memory_percent': memory_percent,
                'memory_available_gb': round(memory_available_gb, 2),
                'disk_percent': round(disk_percent, 2),
                'disk_free_gb': round(disk_free_gb, 2)
            },
            'gpu': gpu_metrics,
            'training': {
                'active_jobs': active_jobs,
                'queued_jobs': queued_jobs,
                'completed_today': completed_jobs_today,
                'failed_today': failed_jobs_today
            }
        }
        
        # Store metrics in database (you might want to create a metrics table)
        # For now, just log them
        logger.info(f"System metrics updated: CPU {cpu_percent}%, Memory {memory_percent}%, Active jobs {active_jobs}")
        
        return metrics
    
    except Exception as e:
        logger.error(f"Failed to update system metrics: {e}")
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.monitoring_tasks.check_training_jobs')
def check_training_jobs(self) -> Dict[str, Any]:
    """
    Check status of running training jobs and handle stalled jobs.
    
    Returns:
        Dict with job check results
    """
    logger.info("Checking training job status")
    
    try:
        # Get running jobs
        running_jobs = self.db.query(TrainingJob).filter(
            TrainingJob.status == JobStatus.RUNNING.value
        ).all()
        
        stalled_jobs = []
        healthy_jobs = []
        
        stale_threshold = datetime.utcnow() - timedelta(hours=24)  # 24 hours without update
        
        for job in running_jobs:
            # Check if job has been running too long without updates
            last_update = job.updated_at or job.started_at
            
            if last_update and last_update < stale_threshold:
                # Mark as stalled
                job.status = JobStatus.FAILED.value
                job.error_message = "Job stalled - no updates for 24+ hours"
                job.finished_at = datetime.utcnow()
                stalled_jobs.append(job.id)
                
                logger.warning(f"Marked job {job.id} as stalled")
            else:
                healthy_jobs.append(job.id)
        
        # Check for zombie processes (jobs marked as running but Celery task doesn't exist)
        # This would require checking Celery's active tasks
        
        self.db.commit()
        
        return {
            'checked_jobs': len(running_jobs),
            'healthy_jobs': healthy_jobs,
            'stalled_jobs': stalled_jobs,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Failed to check training jobs: {e}")
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.monitoring_tasks.cleanup_expired_jobs')
def cleanup_expired_jobs(self, retention_days: int = 30) -> Dict[str, Any]:
    """
    Clean up old completed and failed training jobs.
    
    Args:
        retention_days: Number of days to retain job records
    
    Returns:
        Dict with cleanup results
    """
    logger.info(f"Starting cleanup of jobs older than {retention_days} days")
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        # Find old jobs to clean up
        old_jobs = self.db.query(TrainingJob).filter(
            TrainingJob.status.in_([JobStatus.COMPLETED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value]),
            TrainingJob.finished_at < cutoff_date
        ).all()
        
        cleaned_jobs = []
        errors = []
        
        for job in old_jobs:
            try:
                # Clean up associated files
                cleanup_result = _cleanup_job_artifacts(job)
                
                # Remove job record
                self.db.delete(job)
                
                cleaned_jobs.append({
                    'job_id': job.id,
                    'status': job.status,
                    'finished_at': job.finished_at.isoformat(),
                    'artifacts_cleaned': cleanup_result['cleaned_files']
                })
                
            except Exception as e:
                logger.error(f"Failed to cleanup job {job.id}: {e}")
                errors.append({
                    'job_id': job.id,
                    'error': str(e)
                })
        
        self.db.commit()
        
        logger.info(f"Cleaned up {len(cleaned_jobs)} old training jobs")
        
        return {
            'retention_days': retention_days,
            'cleaned_jobs': len(cleaned_jobs),
            'errors': len(errors),
            'details': cleaned_jobs,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Failed to cleanup expired jobs: {e}")
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.monitoring_tasks.check_disk_space')
def check_disk_space(self, warning_threshold: float = 80.0, critical_threshold: float = 90.0) -> Dict[str, Any]:
    """
    Check disk space usage and send alerts if thresholds are exceeded.
    
    Args:
        warning_threshold: Warning threshold percentage
        critical_threshold: Critical threshold percentage
    
    Returns:
        Dict with disk space status
    """
    try:
        # Check main disk
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        
        # Check training data directory
        training_data_path = 'training_data'
        training_disk = psutil.disk_usage(training_data_path) if os.path.exists(training_data_path) else disk
        training_disk_percent = (training_disk.used / training_disk.total) * 100
        
        # Check models directory
        models_path = 'models'
        models_disk = psutil.disk_usage(models_path) if os.path.exists(models_path) else disk
        models_disk_percent = (models_disk.used / models_disk.total) * 100
        
        # Determine alert level
        max_usage = max(disk_percent, training_disk_percent, models_disk_percent)
        
        if max_usage >= critical_threshold:
            alert_level = 'critical'
        elif max_usage >= warning_threshold:
            alert_level = 'warning'
        else:
            alert_level = 'ok'
        
        result = {
            'alert_level': alert_level,
            'thresholds': {
                'warning': warning_threshold,
                'critical': critical_threshold
            },
            'usage': {
                'system': {
                    'percent': round(disk_percent, 2),
                    'free_gb': round(disk.free / (1024**3), 2),
                    'total_gb': round(disk.total / (1024**3), 2)
                },
                'training_data': {
                    'percent': round(training_disk_percent, 2),
                    'free_gb': round(training_disk.free / (1024**3), 2)
                },
                'models': {
                    'percent': round(models_disk_percent, 2),
                    'free_gb': round(models_disk.free / (1024**3), 2)
                }
            },
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if alert_level != 'ok':
            logger.warning(f"Disk space {alert_level}: {max_usage:.1f}% used")
            # Here you would send alerts via email, Slack, etc.
        
        return result
    
    except Exception as e:
        logger.error(f"Failed to check disk space: {e}")
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.monitoring_tasks.generate_health_report')
def generate_health_report(self) -> Dict[str, Any]:
    """
    Generate comprehensive system health report.
    
    Returns:
        Dict with complete health status
    """
    logger.info("Generating system health report")
    
    try:
        # Get system metrics
        system_metrics = update_system_metrics.apply().get()
        
        # Get job status
        job_status = check_training_jobs.apply().get()
        
        # Get disk space
        disk_status = check_disk_space.apply().get()
        
        # Get database health
        db_health = _check_database_health()
        
        # Get Celery health
        celery_health = _check_celery_health()
        
        # Determine overall health
        health_issues = []
        
        if system_metrics['system']['cpu_percent'] > 90:
            health_issues.append("High CPU usage")
        
        if system_metrics['system']['memory_percent'] > 90:
            health_issues.append("High memory usage")
        
        if disk_status['alert_level'] in ['warning', 'critical']:
            health_issues.append(f"Disk space {disk_status['alert_level']}")
        
        if not db_health['healthy']:
            health_issues.append("Database issues")
        
        if not celery_health['healthy']:
            health_issues.append("Celery worker issues")
        
        overall_status = 'healthy' if not health_issues else 'degraded' if len(health_issues) < 3 else 'unhealthy'
        
        report = {
            'overall_status': overall_status,
            'health_issues': health_issues,
            'timestamp': datetime.utcnow().isoformat(),
            'components': {
                'system': system_metrics,
                'jobs': job_status,
                'storage': disk_status,
                'database': db_health,
                'celery': celery_health
            },
            'recommendations': _generate_health_recommendations(system_metrics, disk_status, job_status)
        }
        
        logger.info(f"Health report generated - Status: {overall_status}")
        
        return report
    
    except Exception as e:
        logger.error(f"Failed to generate health report: {e}")
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.monitoring_tasks.cleanup_audit_logs')
def cleanup_audit_logs(self, retention_days: int = 90) -> Dict[str, Any]:
    """
    Clean up old audit log entries.
    
    Args:
        retention_days: Number of days to retain audit logs
    
    Returns:
        Dict with cleanup results
    """
    logger.info(f"Starting cleanup of audit logs older than {retention_days} days")
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        # Count old entries
        old_entries = self.db.query(AuditLog).filter(
            AuditLog.created_at < cutoff_date
        )
        
        count_before = old_entries.count()
        
        # Delete old entries
        old_entries.delete()
        
        self.db.commit()
        
        logger.info(f"Cleaned up {count_before} old audit log entries")
        
        return {
            'retention_days': retention_days,
            'deleted_entries': count_before,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Failed to cleanup audit logs: {e}")
        raise

# Helper functions
def _get_gpu_metrics() -> Dict[str, Any]:
    """Get GPU metrics if available"""
    try:
        import pynvml
        
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        
        gpu_metrics = {
            'available': True,
            'device_count': device_count,
            'devices': []
        }
        
        for i in range(device_count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
            
            # Memory info
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            mem_total = mem_info.total / (1024**3)  # GB
            mem_used = mem_info.used / (1024**3)   # GB
            mem_percent = (mem_info.used / mem_info.total) * 100
            
            # Utilization
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            gpu_util = util.gpu
            
            # Temperature
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            
            gpu_metrics['devices'].append({
                'index': i,
                'name': name,
                'memory_total_gb': round(mem_total, 2),
                'memory_used_gb': round(mem_used, 2),
                'memory_percent': round(mem_percent, 2),
                'gpu_utilization': gpu_util,
                'temperature_c': temp
            })
        
        return gpu_metrics
    
    except ImportError:
        return {'available': False, 'reason': 'pynvml not installed'}
    except Exception as e:
        return {'available': False, 'reason': str(e)}

def _cleanup_job_artifacts(job: TrainingJob) -> Dict[str, Any]:
    """Clean up artifacts for a training job"""
    from pathlib import Path
    
    cleaned_files = 0
    freed_bytes = 0
    
    # Clean up model artifacts
    if job.run_id:
        artifacts_dir = Path('models') / 'trained' / job.dataset_id / job.run_id
        if artifacts_dir.exists():
            for file_path in artifacts_dir.rglob('*'):
                if file_path.is_file():
                    freed_bytes += file_path.stat().st_size
                    file_path.unlink()
                    cleaned_files += 1
            
            # Remove empty directories
            try:
                artifacts_dir.rmdir()
            except OSError:
                pass
    
    # Clean up log files
    if job.run_id:
        logs_dir = Path('logs') / 'training' / job.run_id
        if logs_dir.exists():
            for file_path in logs_dir.rglob('*'):
                if file_path.is_file():
                    freed_bytes += file_path.stat().st_size
                    file_path.unlink()
                    cleaned_files += 1
            
            try:
                logs_dir.rmdir()
            except OSError:
                pass
    
    return {
        'cleaned_files': cleaned_files,
        'freed_bytes': freed_bytes
    }

def _check_database_health() -> Dict[str, Any]:
    """Check database health"""
    try:
        from database.config import check_database_health
        return check_database_health()
    except Exception as e:
        return {
            'healthy': False,
            'error': str(e)
        }

def _check_celery_health() -> Dict[str, Any]:
    """Check Celery worker health"""
    try:
        from training.celery_app import check_celery_health
        return check_celery_health()
    except Exception as e:
        return {
            'healthy': False,
            'error': str(e)
        }

def _generate_health_recommendations(system_metrics: Dict, disk_status: Dict, job_status: Dict) -> List[str]:
    """Generate health recommendations based on metrics"""
    recommendations = []
    
    # CPU recommendations
    if system_metrics['system']['cpu_percent'] > 80:
        recommendations.append("Consider scaling up CPU resources or reducing concurrent training jobs")
    
    # Memory recommendations
    if system_metrics['system']['memory_percent'] > 80:
        recommendations.append("Monitor memory usage and consider increasing available RAM")
    
    # Disk recommendations
    if disk_status['alert_level'] == 'critical':
        recommendations.append("Critical: Clean up old training artifacts immediately")
    elif disk_status['alert_level'] == 'warning':
        recommendations.append("Warning: Consider cleaning up old files or expanding storage")
    
    # Job recommendations
    if len(job_status['stalled_jobs']) > 0:
        recommendations.append(f"Investigate {len(job_status['stalled_jobs'])} stalled training jobs")
    
    # GPU recommendations
    if system_metrics.get('gpu', {}).get('available'):
        for gpu in system_metrics['gpu']['devices']:
            if gpu['temperature_c'] > 80:
                recommendations.append(f"GPU {gpu['index']} running hot - check cooling")
    
    return recommendations

# Export tasks
__all__ = [
    'update_system_metrics',
    'check_training_jobs',
    'cleanup_expired_jobs',
    'check_disk_space',
    'generate_health_report',
    'cleanup_audit_logs'
]