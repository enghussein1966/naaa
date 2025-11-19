"""
Task queue manager for background processing
"""
import redis
from rq import Queue, Connection, Worker
from typing import Any, Dict
import os


class TaskQueueManager:
    """Manager for task queues using Redis and RQ"""
    
    def __init__(self):
        """Initialize the task queue manager"""
        self.redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        self.connection = redis.from_url(self.redis_url)
        self.queues: Dict[str, Queue] = {}
        
    def get_queue(self, queue_name: str = 'default') -> Queue:
        """Get or create a queue by name"""
        if queue_name not in self.queues:
            with Connection(self.connection):
                self.queues[queue_name] = Queue(queue_name)
        return self.queues[queue_name]
    
    def enqueue_task(
        self, 
        func: Any, 
        *args: Any, 
        queue_name: str = 'default',
        **kwargs: Any
    ) -> str:
        """
        Enqueue a task for background processing
        
        Args:
            func: The function to execute
            *args: Positional arguments for the function
            queue_name: Name of the queue to use
            **kwargs: Keyword arguments for the function
            
        Returns:
            str: Job ID for tracking the task
        """
        queue = self.get_queue(queue_name)
        job = queue.enqueue(func, *args, **kwargs)
        return job.id
    
    def get_job_status(
        self, 
        job_id: str, 
        queue_name: str = 'default'
    ) -> Dict[str, Any]:
        """
        Get the status of a job
        
        Args:
            job_id: The ID of the job to check
            queue_name: Name of the queue to check
            
        Returns:
            Dict containing job status information
        """
        queue = self.get_queue(queue_name)
        job = queue.fetch_job(job_id)
        
        if job is None:
            return {
                'status': 'not_found',
                'result': None
            }
        
        return {
            'status': job.get_status(),
            'result': job.result if job.is_finished else None,
            'error': str(job.exc_info) if job.is_failed else None
        }
    
    def start_worker(self, queue_names: list = ['default']):
        """
        Start a worker for processing tasks
        
        Args:
            queue_names: List of queue names to process
        """
        with Connection(self.connection):
            worker = Worker(queue_names)
            worker.work()


# Global instance
task_manager = TaskQueueManager()