"""
Celery configuration and task definitions for background job processing.
Handles training jobs, file processing, and other async operations.
"""

import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from celery import Celery, Task
from celery.signals import task_prerun, task_postrun, task_failure
from sqlalchemy.orm import sessionmaker

# Import our modules
from database.config import get_database
from database.models import TrainingJob, ModelArtifact, AuditLog, JobStatus
from core.rbac import get_quota_tracker

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Celery configuration
CELERY_BROKER_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

# Create Celery app
celery_app = Celery(
    'training_dashboard',
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=[
        'training.tasks.training_tasks',
        'training.tasks.file_tasks',
        'training.tasks.monitoring_tasks'
    ]
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Worker settings
    worker_max_tasks_per_child=1000,
    worker_disable_rate_limits=False,
    worker_log_format='[%(asctime)s: %(levelname)s/%(processName)s] %(message)s',
    
    # Task routing
    task_routes={
        'training.tasks.training_tasks.*': {'queue': 'training'},
        'training.tasks.file_tasks.*': {'queue': 'files'},
        'training.tasks.monitoring_tasks.*': {'queue': 'monitoring'},
    },
    
    # Result settings
    result_expires=3600,
    
    # Beat schedule for periodic tasks
    beat_schedule={
        'cleanup-expired-jobs': {
            'task': 'training.tasks.monitoring_tasks.cleanup_expired_jobs',
            'schedule': timedelta(hours=1),
        },
        'update-system-metrics': {
            'task': 'training.tasks.monitoring_tasks.update_system_metrics',
            'schedule': timedelta(minutes=5),
        },
        'check-training-jobs': {
            'task': 'training.tasks.monitoring_tasks.check_training_jobs',
            'schedule': timedelta(minutes=1),
        },
    },
)

class DatabaseTask(Task):
    """Base task class with database session management"""
    
    def __init__(self):
        self.db = None
        self._session_factory = None
    
    def get_db_session(self):
        """Get database session for this task"""
        if self._session_factory is None:
            db_instance = get_database()
            self._session_factory = sessionmaker(bind=db_instance.engine)
        return self._session_factory()
    
    def __call__(self, *args, **kwargs):
        """Execute task with database session"""
        with self.get_db_session() as session:
            self.db = session
            try:
                result = self.run(*args, **kwargs)
                session.commit()
                return result
            except Exception as e:
                session.rollback()
                logger.error(f"Task {self.name} failed: {e}")
                raise
            finally:
                self.db = None

# Task signal handlers
@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **kwds):
    """Handler for task prerun signal"""
    logger.info(f"Task {task.name}[{task_id}] started")

@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, retval=None, state=None, **kwds):
    """Handler for task postrun signal"""
    logger.info(f"Task {task.name}[{task_id}] completed with state: {state}")

@task_failure.connect  
def task_failure_handler(sender=None, task_id=None, exception=None, traceback=None, einfo=None, **kwds):
    """Handler for task failure signal"""
    logger.error(f"Task {sender.name}[{task_id}] failed: {exception}")
    
    # Update job status in database if it's a training task
    if 'training' in sender.name and task_id:
        try:
            db = get_database()
            with db.get_session() as session:
                job = session.query(TrainingJob).filter(
                    TrainingJob.id == task_id
                ).first()
                
                if job:
                    job.status = JobStatus.FAILED.value
                    job.error_message = str(exception)
                    job.error_traceback = str(traceback) if traceback else None
                    job.finished_at = datetime.utcnow()
                    session.commit()
                    logger.info(f"Updated job {task_id} status to FAILED")
        except Exception as e:
            logger.error(f"Failed to update job status: {e}")

# Task monitoring utilities
class TaskMonitor:
    """Utilities for monitoring task execution"""
    
    @staticmethod
    def get_active_tasks() -> Dict[str, Any]:
        """Get information about active tasks"""
        inspect = celery_app.control.inspect()
        
        active_tasks = {}
        
        # Get active tasks from all workers
        active = inspect.active()
        if active:
            for worker, tasks in active.items():
                active_tasks[worker] = {
                    'count': len(tasks),
                    'tasks': [
                        {
                            'id': task['id'],
                            'name': task['name'],
                            'args': task['args'],
                            'kwargs': task['kwargs'],
                            'time_start': task.get('time_start')
                        }
                        for task in tasks
                    ]
                }
        
        return active_tasks
    
    @staticmethod
    def get_worker_stats() -> Dict[str, Any]:
        """Get worker statistics"""
        inspect = celery_app.control.inspect()
        
        stats = {}
        
        # Get worker statistics
        worker_stats = inspect.stats()
        if worker_stats:
            for worker, data in worker_stats.items():
                stats[worker] = {
                    'total_tasks': data.get('total', {}),
                    'pool': data.get('pool', {}),
                    'rusage': data.get('rusage', {}),
                    'broker': data.get('broker', {})
                }
        
        return stats
    
    @staticmethod
    def get_queue_lengths() -> Dict[str, int]:
        """Get queue lengths"""
        # This would require Redis connection to get accurate queue lengths
        # For now, return placeholder data
        return {
            'training': 0,
            'files': 0,
            'monitoring': 0
        }

# Job management utilities
class JobManager:
    """Utilities for managing training jobs"""
    
    def __init__(self):
        self.db = get_database()
    
    def submit_training_job(self, job_id: str, job_spec: Dict[str, Any]) -> str:
        """Submit a training job to the queue"""
        from training.tasks.training_tasks import run_training_job
        
        # Submit job to Celery
        task = run_training_job.apply_async(
            args=[job_id, job_spec],
            task_id=job_id,
            queue='training'
        )
        
        # Update job status
        with self.db.get_session() as session:
            job = session.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if job:
                job.status = JobStatus.RUNNING.value
                job.started_at = datetime.utcnow()
                session.commit()
        
        logger.info(f"Submitted training job {job_id} to queue")
        return task.id
    
    def cancel_training_job(self, job_id: str) -> bool:
        """Cancel a training job"""
        # Revoke the task
        celery_app.control.revoke(job_id, terminate=True)
        
        # Update job status
        with self.db.get_session() as session:
            job = session.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if job:
                job.status = JobStatus.CANCELLED.value
                job.cancelled_at = datetime.utcnow()
                session.commit()
                return True
        
        return False
    
    def get_job_progress(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get training job progress"""
        # Check task state
        task_result = celery_app.AsyncResult(job_id)
        
        progress_info = {
            'task_id': job_id,
            'state': task_result.state,
            'info': task_result.info
        }
        
        # Get database info
        with self.db.get_session() as session:
            job = session.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if job:
                progress_info.update({
                    'status': job.status,
                    'current_epoch': job.current_epoch,
                    'total_epochs': job.total_epochs,
                    'progress_percentage': job.progress_percentage,
                    'metrics': job.metrics_json,
                    'error_message': job.error_message
                })
        
        return progress_info

# Quota management integration
class QuotaManager:
    """Manages quota usage for training jobs"""
    
    def __init__(self):
        self.db = get_database()
    
    def check_training_quota(self, user_id: str) -> bool:
        """Check if user can start a new training job"""
        with self.db.get_session() as session:
            quota_tracker = get_quota_tracker(session)
            
            # Check monthly training job quota
            current_jobs = session.query(TrainingJob).filter(
                TrainingJob.user_id == user_id,
                TrainingJob.created_at >= datetime.utcnow().replace(day=1, hour=0, minute=0, second=0)
            ).count()
            
            # Get user's plan limits (this would be implemented with actual quota checking)
            # For now, return True
            return True
    
    def increment_training_quota(self, user_id: str) -> bool:
        """Increment training quota usage"""
        with self.db.get_session() as session:
            quota_tracker = get_quota_tracker(session)
            return quota_tracker.increment_usage(user_id, 'training_jobs', 1)

# Health check utilities
def check_celery_health() -> Dict[str, Any]:
    """Check Celery system health"""
    try:
        # Check if broker is accessible
        inspect = celery_app.control.inspect()
        
        # Get worker status
        stats = inspect.stats()
        active = inspect.active()
        
        # Check if workers are available
        workers_available = stats is not None and len(stats) > 0
        
        # Get queue info
        monitor = TaskMonitor()
        active_tasks = monitor.get_active_tasks()
        queue_lengths = monitor.get_queue_lengths()
        
        return {
            'status': 'healthy' if workers_available else 'unhealthy',
            'workers_available': workers_available,
            'worker_count': len(stats) if stats else 0,
            'active_tasks': sum(info['count'] for info in active_tasks.values()),
            'queue_lengths': queue_lengths,
            'broker_url': CELERY_BROKER_URL,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        return {
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }

# Global instances
task_monitor = TaskMonitor()
job_manager = JobManager()
quota_manager = QuotaManager()

# Export commonly used items
__all__ = [
    'celery_app', 'DatabaseTask', 'TaskMonitor', 'JobManager', 'QuotaManager',
    'task_monitor', 'job_manager', 'quota_manager', 
    'check_celery_health'
]