"""
Real-time Processing Pipeline System
Provides asynchronous, scalable processing pipelines for media analysis
"""

import asyncio
import uuid
from typing import Any, Dict, List, Optional, Callable, Union, AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing as mp

from core.config import get_config
from core.logging import get_logger
from core.exceptions import ProcessingError, ErrorCode
from core.performance import measure_performance, performance_context
from core.cache import cache_get, cache_set

logger = get_logger(__name__)
config = get_config()

class PipelineStage(str, Enum):
    """Pipeline processing stages"""
    INTAKE = "intake"
    VALIDATION = "validation"
    PREPROCESSING = "preprocessing"
    FEATURE_EXTRACTION = "feature_extraction"
    PROCESSING = "processing"
    POSTPROCESSING = "postprocessing"
    STORAGE = "storage"
    NOTIFICATION = "notification"

class TaskStatus(str, Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

@dataclass
class PipelineTask:
    """Individual pipeline task"""
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    stage: PipelineStage = PipelineStage.INTAKE
    status: TaskStatus = TaskStatus.PENDING
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    priority: int = 5  # 1-10, higher = more priority
    
    @property
    def duration(self) -> Optional[float]:
        """Get task duration in seconds"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    @property
    def is_complete(self) -> bool:
        """Check if task is complete"""
        return self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
    
    @property
    def can_retry(self) -> bool:
        """Check if task can be retried"""
        return self.status == TaskStatus.FAILED and self.retry_count < self.max_retries

class PipelineProcessor:
    """Base class for pipeline processors"""
    
    def __init__(self, stage: PipelineStage, name: str):
        self.stage = stage
        self.name = name
        self.logger = get_logger(f"Pipeline.{name}")
    
    async def process(self, task: PipelineTask) -> PipelineTask:
        """Process a pipeline task"""
        raise NotImplementedError
    
    async def validate_input(self, task: PipelineTask) -> bool:
        """Validate task input"""
        return True
    
    async def handle_error(self, task: PipelineTask, error: Exception) -> PipelineTask:
        """Handle processing errors"""
        task.status = TaskStatus.FAILED
        task.error_message = str(error)
        task.completed_at = datetime.utcnow()
        self.logger.error(f"Task {task.task_id} failed in {self.name}: {error}")
        return task

class MediaValidationProcessor(PipelineProcessor):
    """Validates uploaded media files"""
    
    def __init__(self):
        super().__init__(PipelineStage.VALIDATION, "MediaValidator")
    
    async def process(self, task: PipelineTask) -> PipelineTask:
        """Validate media file"""
        try:
            file_path = task.data.get("file_path")
            if not file_path or not Path(file_path).exists():
                raise ProcessingError("File not found", ErrorCode.FILE_NOT_FOUND)
            
            # Check file size
            file_size = Path(file_path).stat().st_size
            if file_size > config.media.max_file_size:
                raise ProcessingError("File too large", ErrorCode.FILE_TOO_LARGE)
            
            # Validate file type
            file_type = config.get_file_type(file_path)
            if not file_type:
                raise ProcessingError("Unsupported file type", ErrorCode.UNSUPPORTED_FORMAT)
            
            task.data["file_type"] = file_type
            task.data["file_size"] = file_size
            task.metadata["validation_passed"] = True
            task.status = TaskStatus.COMPLETED
            
            self.logger.info(f"Validated {file_type} file: {Path(file_path).name}")
            return task
            
        except Exception as e:
            return await self.handle_error(task, e)

class FeatureExtractionProcessor(PipelineProcessor):
    """Extracts features from media files"""
    
    def __init__(self):
        super().__init__(PipelineStage.FEATURE_EXTRACTION, "FeatureExtractor")
        self._processors = {}
    
    async def process(self, task: PipelineTask) -> PipelineTask:
        """Extract features from media file"""
        try:
            file_path = task.data["file_path"]
            file_type = task.data["file_type"]
            algorithm = task.data.get("algorithm", "auto")
            
            # Check cache first
            cache_key = f"features:{file_type}:{algorithm}:{Path(file_path).name}"
            cached_features = await cache_get(cache_key)
            
            if cached_features:
                task.data["features"] = cached_features
                task.metadata["from_cache"] = True
                self.logger.info(f"Features loaded from cache for {Path(file_path).name}")
            else:
                # Extract features
                processor = await self._get_processor(file_type)
                features = await processor.extract_features(file_path, algorithm)
                
                task.data["features"] = features
                task.metadata["from_cache"] = False
                
                # Cache features
                await cache_set(cache_key, features, ttl=config.cache.cache_ttl_hours * 3600)
                
                self.logger.info(f"Extracted {file_type} features using {algorithm}")
            
            task.status = TaskStatus.COMPLETED
            return task
            
        except Exception as e:
            return await self.handle_error(task, e)
    
    async def _get_processor(self, file_type: str):
        """Get processor for file type"""
        if file_type not in self._processors:
            if file_type == "image":
                from processors.image_processor import ImageProcessor
                self._processors[file_type] = ImageProcessor()
            # Add other processors as needed
        
        return self._processors[file_type]

class ComparisonProcessor(PipelineProcessor):
    """Performs media comparisons"""
    
    def __init__(self):
        super().__init__(PipelineStage.PROCESSING, "Comparator")
    
    async def process(self, task: PipelineTask) -> PipelineTask:
        """Compare two media files"""
        try:
            source_path = task.data["source_path"]
            target_path = task.data["target_path"]
            algorithm = task.data.get("algorithm", "auto")
            file_type = task.data["file_type"]
            
            # Check cache
            cache_key = f"comparison:{file_type}:{algorithm}:{Path(source_path).name}:{Path(target_path).name}"
            cached_result = await cache_get(cache_key)
            
            if cached_result:
                task.data["comparison_result"] = cached_result
                task.metadata["from_cache"] = True
                self.logger.info(f"Comparison result loaded from cache")
            else:
                # Perform comparison
                processor = await self._get_processor(file_type)
                result = await processor.compare(source_path, target_path, algorithm)
                
                task.data["comparison_result"] = result.to_dict()
                task.metadata["from_cache"] = False
                
                # Cache result
                await cache_set(cache_key, result.to_dict(), ttl=3600)  # 1 hour TTL
                
                self.logger.info(f"Completed {file_type} comparison with similarity: {result.similarity_score:.3f}")
            
            task.status = TaskStatus.COMPLETED
            return task
            
        except Exception as e:
            return await self.handle_error(task, e)
    
    async def _get_processor(self, file_type: str):
        """Get processor for file type"""
        if file_type == "image":
            from processors.image_processor import ImageProcessor
            return ImageProcessor()
        # Add other processors as needed

class StorageProcessor(PipelineProcessor):
    """Stores results in database"""
    
    def __init__(self):
        super().__init__(PipelineStage.STORAGE, "Storage")
    
    async def process(self, task: PipelineTask) -> PipelineTask:
        """Store results in database"""
        try:
            from database.connection import session_scope
            from database.models import MediaItem, Comparison
            
            with session_scope() as db:
                if "media_item" in task.data:
                    # Store media item
                    media_data = task.data["media_item"]
                    media_item = MediaItem(**media_data)
                    db.add(media_item)
                    db.commit()
                    task.data["media_item_id"] = media_item.id
                
                if "comparison_result" in task.data:
                    # Store comparison result
                    comp_data = task.data["comparison_result"]
                    comparison = Comparison(
                        source_media_id=task.data["source_media_id"],
                        target_media_id=task.data["target_media_id"],
                        comparison_type=task.data["file_type"],
                        algorithm_used=comp_data.get("algorithm_used"),
                        similarity_score=comp_data.get("similarity_score"),
                        results=comp_data
                    )
                    db.add(comparison)
                    db.commit()
                    task.data["comparison_id"] = comparison.id
            
            task.status = TaskStatus.COMPLETED
            self.logger.info(f"Stored results in database")
            return task
            
        except Exception as e:
            return await self.handle_error(task, e)

class ProcessingPipeline:
    """Main processing pipeline orchestrator"""
    
    def __init__(self, max_concurrent_tasks: int = None):
        self.max_concurrent_tasks = max_concurrent_tasks or config.media.max_concurrent_jobs
        self._task_queue: asyncio.Queue = asyncio.Queue()
        self._active_tasks: Dict[str, PipelineTask] = {}
        self._completed_tasks: Dict[str, PipelineTask] = {}
        self._processors: Dict[PipelineStage, PipelineProcessor] = {}
        self._running = False
        self._workers: List[asyncio.Task] = []
        
        # Initialize processors
        self._initialize_processors()
    
    def _initialize_processors(self):
        """Initialize pipeline processors"""
        self._processors[PipelineStage.VALIDATION] = MediaValidationProcessor()
        self._processors[PipelineStage.FEATURE_EXTRACTION] = FeatureExtractionProcessor()
        self._processors[PipelineStage.PROCESSING] = ComparisonProcessor()
        self._processors[PipelineStage.STORAGE] = StorageProcessor()
        
        logger.info("Pipeline processors initialized")
    
    async def start(self):
        """Start the processing pipeline"""
        if self._running:
            return
        
        self._running = True
        
        # Start worker tasks
        for i in range(self.max_concurrent_tasks):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self._workers.append(worker)
        
        logger.info(f"Processing pipeline started with {self.max_concurrent_tasks} workers")
    
    async def stop(self):
        """Stop the processing pipeline"""
        if not self._running:
            return
        
        self._running = False
        
        # Cancel all workers
        for worker in self._workers:
            worker.cancel()
        
        # Wait for workers to finish
        await asyncio.gather(*self._workers, return_exceptions=True)
        self._workers.clear()
        
        logger.info("Processing pipeline stopped")
    
    async def submit_task(self, task: PipelineTask) -> str:
        """Submit a task to the pipeline"""
        await self._task_queue.put(task)
        self._active_tasks[task.task_id] = task
        
        logger.info(f"Task {task.task_id} submitted to pipeline")
        return task.task_id
    
    async def get_task_status(self, task_id: str) -> Optional[PipelineTask]:
        """Get task status"""
        if task_id in self._active_tasks:
            return self._active_tasks[task_id]
        elif task_id in self._completed_tasks:
            return self._completed_tasks[task_id]
        return None
    
    async def _worker(self, worker_name: str):
        """Pipeline worker"""
        logger.info(f"Pipeline worker {worker_name} started")
        
        while self._running:
            try:
                # Get next task
                task = await asyncio.wait_for(self._task_queue.get(), timeout=1.0)
                
                async with performance_context(f"pipeline.{task.stage.value}"):
                    await self._process_task(task)
                
                self._task_queue.task_done()
                
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Worker {worker_name} error: {e}")
        
        logger.info(f"Pipeline worker {worker_name} stopped")
    
    @measure_performance("pipeline.process_task")
    async def _process_task(self, task: PipelineTask):
        """Process a single task"""
        try:
            task.status = TaskStatus.RUNNING
            task.started_at = datetime.utcnow()
            
            # Get processor for current stage
            processor = self._processors.get(task.stage)
            if not processor:
                raise ProcessingError(f"No processor for stage: {task.stage}", ErrorCode.PROCESSING_FAILED)
            
            # Process task
            processed_task = await processor.process(task)
            
            # Handle completion
            if processed_task.status == TaskStatus.COMPLETED:
                processed_task.completed_at = datetime.utcnow()
                
                # Move to completed tasks
                self._completed_tasks[processed_task.task_id] = processed_task
                if processed_task.task_id in self._active_tasks:
                    del self._active_tasks[processed_task.task_id]
                
                logger.info(f"Task {processed_task.task_id} completed in {processed_task.duration:.2f}s")
            
            elif processed_task.status == TaskStatus.FAILED and processed_task.can_retry:
                # Retry failed task
                processed_task.status = TaskStatus.RETRYING
                processed_task.retry_count += 1
                processed_task.started_at = None
                
                await self._task_queue.put(processed_task)
                logger.info(f"Retrying task {processed_task.task_id} (attempt {processed_task.retry_count})")
            
            else:
                # Task failed permanently
                processed_task.completed_at = datetime.utcnow()
                self._completed_tasks[processed_task.task_id] = processed_task
                if processed_task.task_id in self._active_tasks:
                    del self._active_tasks[processed_task.task_id]
                
                logger.error(f"Task {processed_task.task_id} failed permanently: {processed_task.error_message}")
        
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            
            self._completed_tasks[task.task_id] = task
            if task.task_id in self._active_tasks:
                del self._active_tasks[task.task_id]
            
            logger.error(f"Task {task.task_id} processing failed: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pipeline statistics"""
        active_count = len(self._active_tasks)
        completed_count = len(self._completed_tasks)
        
        # Calculate success rate
        failed_count = sum(1 for task in self._completed_tasks.values() if task.status == TaskStatus.FAILED)
        success_rate = (completed_count - failed_count) / completed_count if completed_count > 0 else 0
        
        # Calculate average processing time
        completed_tasks = [t for t in self._completed_tasks.values() if t.duration]
        avg_duration = sum(t.duration for t in completed_tasks) / len(completed_tasks) if completed_tasks else 0
        
        return {
            "running": self._running,
            "workers": len(self._workers),
            "max_concurrent_tasks": self.max_concurrent_tasks,
            "active_tasks": active_count,
            "completed_tasks": completed_count,
            "queue_size": self._task_queue.qsize(),
            "success_rate": success_rate,
            "average_duration": avg_duration,
            "failed_tasks": failed_count
        }

# Global pipeline instance
_pipeline: Optional[ProcessingPipeline] = None

def get_pipeline() -> ProcessingPipeline:
    """Get global pipeline instance"""
    global _pipeline
    if _pipeline is None:
        _pipeline = ProcessingPipeline()
    return _pipeline

async def start_pipeline():
    """Start the global pipeline"""
    await get_pipeline().start()

async def stop_pipeline():
    """Stop the global pipeline"""
    await get_pipeline().stop()

async def submit_media_validation_task(file_path: str, **metadata) -> str:
    """Submit media validation task"""
    task = PipelineTask(
        stage=PipelineStage.VALIDATION,
        data={"file_path": file_path},
        metadata=metadata
    )
    return await get_pipeline().submit_task(task)

async def submit_feature_extraction_task(file_path: str, file_type: str, algorithm: str = "auto", **metadata) -> str:
    """Submit feature extraction task"""
    task = PipelineTask(
        stage=PipelineStage.FEATURE_EXTRACTION,
        data={
            "file_path": file_path,
            "file_type": file_type,
            "algorithm": algorithm
        },
        metadata=metadata
    )
    return await get_pipeline().submit_task(task)

async def submit_comparison_task(source_path: str, target_path: str, file_type: str, algorithm: str = "auto", **metadata) -> str:
    """Submit comparison task"""
    task = PipelineTask(
        stage=PipelineStage.PROCESSING,
        data={
            "source_path": source_path,
            "target_path": target_path,
            "file_type": file_type,
            "algorithm": algorithm
        },
        metadata=metadata
    )
    return await get_pipeline().submit_task(task)