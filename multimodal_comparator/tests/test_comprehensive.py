"""
Comprehensive Testing Framework
Provides automated testing for all system components with extensive coverage
"""

import pytest
import asyncio
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any, Generator, AsyncGenerator
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from PIL import Image
import io

from core.config import get_config, init_config, Environment
from core.logging import configure_logging, get_logger
from database.connection import init_database, get_database_manager
from database.models import MediaItem, Comparison, ProcessingJob

logger = get_logger(__name__)

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_config():
    """Initialize test configuration"""
    config = init_config(Environment.TESTING)
    configure_logging(config)
    return config

@pytest.fixture(scope="session")
def test_database(test_config):
    """Initialize test database"""
    # Use in-memory SQLite for tests
    test_config.database.url = "sqlite:///:memory:"
    db_manager = init_database()
    yield db_manager
    db_manager.close_all_connections()

@pytest.fixture
def temp_dir():
    """Create temporary directory for test files"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)

@pytest.fixture
def sample_image_file(temp_dir):
    """Create sample image file for testing"""
    # Create a simple test image
    image = Image.new('RGB', (100, 100), color='red')
    image_path = temp_dir / "test_image.jpg"
    image.save(image_path, "JPEG")
    return image_path

@pytest.fixture
def sample_text_file(temp_dir):
    """Create sample text file for testing"""
    text_path = temp_dir / "test_text.txt"
    with open(text_path, 'w') as f:
        f.write("This is a test text file for multimodal comparison testing.")
    return text_path

@pytest.fixture
async def mock_pipeline():
    """Mock processing pipeline for testing"""
    from core.pipeline import ProcessingPipeline
    
    pipeline = Mock(spec=ProcessingPipeline)
    pipeline.submit_task = Mock(return_value="test-task-id")
    pipeline.get_task_status = Mock(return_value=None)
    pipeline.get_statistics = Mock(return_value={
        "running": True,
        "workers": 2,
        "active_tasks": 0,
        "completed_tasks": 0,
        "queue_size": 0
    })
    
    return pipeline

class TestConfig:
    """Test configuration management"""
    
    def test_config_initialization(self, test_config):
        """Test configuration initialization"""
        assert test_config.app_name == "Multimodal Comparator"
        assert test_config.environment == Environment.TESTING
        assert test_config.debug is True
    
    def test_config_environment_variables(self, monkeypatch):
        """Test configuration with environment variables"""
        monkeypatch.setenv("MC_API_PORT", "9000")
        monkeypatch.setenv("MC_MAX_FILE_SIZE", "200000000")
        
        config = init_config()
        assert config.api.port == 9000
        assert config.media.max_file_size == 200000000
    
    def test_config_file_type_detection(self, test_config):
        """Test file type detection"""
        assert test_config.get_file_type("test.jpg") == "image"
        assert test_config.get_file_type("test.mp4") == "video"
        assert test_config.get_file_type("test.mp3") == "audio"
        assert test_config.get_file_type("test.txt") == "text"
        assert test_config.get_file_type("test.xyz") is None

class TestDatabase:
    """Test database operations"""
    
    @pytest.mark.asyncio
    async def test_database_connection(self, test_database):
        """Test database connection"""
        engine_info = test_database.get_engine_info()
        assert engine_info["initialized"] is True
        assert "sqlite" in engine_info["url"]
    
    def test_media_item_creation(self, test_database, sample_image_file):
        """Test MediaItem model creation"""
        from database.connection import session_scope
        
        with session_scope() as db:
            media_item = MediaItem(
                file_path=str(sample_image_file),
                file_name=sample_image_file.name,
                file_type="image",
                file_size=sample_image_file.stat().st_size,
                mime_type="image/jpeg"
            )
            
            db.add(media_item)
            db.commit()
            
            assert media_item.id is not None
            assert media_item.file_name == sample_image_file.name
            assert media_item.file_type == "image"
    
    def test_comparison_creation(self, test_database, sample_image_file):
        """Test Comparison model creation"""
        from database.connection import session_scope
        
        with session_scope() as db:
            # Create media items
            source_item = MediaItem(
                file_path=str(sample_image_file),
                file_name="source.jpg",
                file_type="image",
                file_size=100,
                mime_type="image/jpeg"
            )
            target_item = MediaItem(
                file_path=str(sample_image_file),
                file_name="target.jpg",
                file_type="image",
                file_size=100,
                mime_type="image/jpeg"
            )
            
            db.add_all([source_item, target_item])
            db.commit()
            
            # Create comparison
            comparison = Comparison(
                source_media_id=source_item.id,
                target_media_id=target_item.id,
                comparison_type="image",
                algorithm_used="phash",
                similarity_score=0.85
            )
            
            db.add(comparison)
            db.commit()
            
            assert comparison.id is not None
            assert comparison.similarity_score == 0.85
            assert comparison.algorithm_used == "phash"

class TestImageProcessor:
    """Test image processing functionality"""
    
    @pytest.fixture
    def image_processor(self):
        """Create image processor instance"""
        from processors.image_processor import ImageProcessor
        return ImageProcessor()
    
    def test_processor_initialization(self, image_processor):
        """Test image processor initialization"""
        algorithms = image_processor.get_algorithms()
        assert "phash" in algorithms
        assert "ssim" in algorithms
        assert "histogram" in algorithms
    
    def test_supported_formats(self, image_processor):
        """Test supported image formats"""
        formats = image_processor.get_supported_formats()
        assert ".jpg" in formats
        assert ".png" in formats
        assert ".bmp" in formats
    
    @pytest.mark.asyncio
    async def test_feature_extraction(self, image_processor, sample_image_file):
        """Test feature extraction"""
        features = image_processor.extract_features(sample_image_file, "phash")
        
        assert "hash" in features
        assert "algorithm" in features
        assert "processing_time_ms" in features
        assert features["algorithm"] == "phash"
    
    @pytest.mark.asyncio
    async def test_image_comparison(self, image_processor, sample_image_file, temp_dir):
        """Test image comparison"""
        # Create second identical image
        image2_path = temp_dir / "test_image2.jpg"
        shutil.copy(sample_image_file, image2_path)
        
        result = image_processor.compare(sample_image_file, image2_path, "phash")
        
        assert result.success is True
        assert result.similarity_score is not None
        assert 0.0 <= result.similarity_score <= 1.0
        assert result.algorithm_used == "phash"
    
    def test_file_validation(self, image_processor, sample_image_file, temp_dir):
        """Test file validation"""
        # Valid file
        assert image_processor.validate_file(sample_image_file) is True
        
        # Non-existent file
        fake_file = temp_dir / "nonexistent.jpg"
        assert image_processor.validate_file(fake_file) is False

class TestCacheSystem:
    """Test caching functionality"""
    
    @pytest.fixture
    async def cache_manager(self):
        """Create cache manager instance"""
        from core.cache import CacheManager
        return CacheManager()
    
    @pytest.mark.asyncio
    async def test_memory_cache(self, cache_manager):
        """Test memory cache operations"""
        # Test set and get
        await cache_manager.set("test_key", {"data": "test_value"})
        result = await cache_manager.get("test_key")
        
        assert result is not None
        assert result["data"] == "test_value"
    
    @pytest.mark.asyncio
    async def test_cache_expiration(self, cache_manager):
        """Test cache expiration"""
        import time
        
        # Set with short TTL
        await cache_manager.set("expire_key", "test_data", ttl=1)
        
        # Should exist immediately
        result = await cache_manager.get("expire_key")
        assert result == "test_data"
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Should be expired
        result = await cache_manager.get("expire_key")
        assert result is None
    
    @pytest.mark.asyncio
    async def test_cache_statistics(self, cache_manager):
        """Test cache statistics"""
        # Perform some operations
        await cache_manager.set("stats_key1", "value1")
        await cache_manager.set("stats_key2", "value2")
        await cache_manager.get("stats_key1")
        await cache_manager.get("nonexistent_key")
        
        stats = cache_manager.get_stats()
        
        assert "backends" in stats
        assert "overall" in stats
        assert stats["overall"]["total_hits"] >= 1
        assert stats["overall"]["total_misses"] >= 1

class TestPerformanceMonitoring:
    """Test performance monitoring"""
    
    @pytest.fixture
    def performance_monitor(self):
        """Create performance monitor instance"""
        from core.performance import PerformanceMonitor
        return PerformanceMonitor()
    
    def test_metric_recording(self, performance_monitor):
        """Test metric recording"""
        performance_monitor.record_metric("test.cpu", 50.5, "percent")
        performance_monitor.record_operation("test_operation", 1.5, True)
        
        stats = performance_monitor.get_operation_stats("test_operation")
        assert "test_operation" in stats
        assert stats["test_operation"].total_calls == 1
        assert stats["test_operation"].avg_time == 1.5
    
    def test_performance_decorator(self):
        """Test performance measurement decorator"""
        from core.performance import measure_performance
        
        @measure_performance("test_decorated_function")
        def test_function():
            return "test_result"
        
        result = test_function()
        assert result == "test_result"

class TestPipelineSystem:
    """Test processing pipeline"""
    
    @pytest.fixture
    async def pipeline(self):
        """Create pipeline instance"""
        from core.pipeline import ProcessingPipeline
        pipeline = ProcessingPipeline(max_concurrent_tasks=2)
        await pipeline.start()
        yield pipeline
        await pipeline.stop()
    
    @pytest.mark.asyncio
    async def test_pipeline_task_submission(self, pipeline, sample_image_file):
        """Test task submission to pipeline"""
        from core.pipeline import PipelineTask, PipelineStage
        
        task = PipelineTask(
            stage=PipelineStage.VALIDATION,
            data={"file_path": str(sample_image_file)}
        )
        
        task_id = await pipeline.submit_task(task)
        assert task_id is not None
        
        # Wait a bit for processing
        await asyncio.sleep(0.1)
        
        task_status = await pipeline.get_task_status(task_id)
        assert task_status is not None
    
    @pytest.mark.asyncio
    async def test_pipeline_statistics(self, pipeline):
        """Test pipeline statistics"""
        stats = pipeline.get_statistics()
        
        assert "running" in stats
        assert "workers" in stats
        assert "active_tasks" in stats
        assert "completed_tasks" in stats
        assert stats["running"] is True

class TestAPIEndpoints:
    """Test API endpoints"""
    
    @pytest.fixture
    async def client(self, test_database):
        """Create test client"""
        from fastapi.testclient import TestClient
        from backend.api.main import app
        
        return TestClient(app)
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "name" in data
        assert "version" in data
    
    @pytest.mark.asyncio
    async def test_upload_endpoint(self, client, sample_image_file):
        """Test file upload endpoint"""
        with open(sample_image_file, "rb") as f:
            files = {"file": ("test.jpg", f, "image/jpeg")}
            response = client.post("/upload", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "media_item" in data

class TestIntegration:
    """Integration tests for complete workflows"""
    
    @pytest.mark.asyncio
    async def test_complete_comparison_workflow(self, test_database, sample_image_file, temp_dir):
        """Test complete comparison workflow"""
        # Create second image
        image2_path = temp_dir / "test_image2.jpg"
        shutil.copy(sample_image_file, image2_path)
        
        # Test the complete workflow
        from backend.services.media_service import MediaService
        from processors.image_processor import ImageProcessor
        from database.connection import session_scope
        
        media_service = MediaService()
        image_processor = ImageProcessor()
        
        with session_scope() as db:
            # Create mock uploaded files
            from unittest.mock import AsyncMock
            
            mock_file1 = AsyncMock()
            mock_file1.filename = "test1.jpg"
            mock_file1.content_type = "image/jpeg"
            mock_file1.read.return_value = sample_image_file.read_bytes()
            
            mock_file2 = AsyncMock()
            mock_file2.filename = "test2.jpg"
            mock_file2.content_type = "image/jpeg"
            mock_file2.read.return_value = image2_path.read_bytes()
            
            # Save files
            media1 = await media_service.save_uploaded_file(mock_file1, db)
            media2 = await media_service.save_uploaded_file(mock_file2, db)
            
            assert media1.id is not None
            assert media2.id is not None
            
            # Compare files
            result = image_processor.compare(media1.file_path, media2.file_path, "phash")
            
            assert result.success is True
            assert result.similarity_score is not None

# Test runner configuration
def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )

# Custom test markers
pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.filterwarnings("ignore::DeprecationWarning")
]