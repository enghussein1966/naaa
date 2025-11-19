"""
Performance and Load Testing
Tests system performance under various loads and stress conditions
"""

import pytest
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any
import statistics
import numpy as np

from core.performance import PerformanceMonitor, measure_performance
from core.cache import get_cache_manager
from core.pipeline import ProcessingPipeline, PipelineTask, PipelineStage

class TestPerformanceBenchmarks:
    """Performance benchmark tests"""
    
    @pytest.fixture
    def performance_monitor(self):
        """Create performance monitor"""
        return PerformanceMonitor()
    
    @pytest.mark.slow
    def test_cache_performance(self):
        """Test cache performance under load"""
        cache_manager = get_cache_manager()
        
        # Warm up
        for i in range(100):
            asyncio.run(cache_manager.set(f"warmup_{i}", f"value_{i}"))
        
        # Benchmark writes
        start_time = time.time()
        for i in range(1000):
            asyncio.run(cache_manager.set(f"perf_test_{i}", f"test_value_{i}"))
        write_time = time.time() - start_time
        
        # Benchmark reads
        start_time = time.time()
        for i in range(1000):
            asyncio.run(cache_manager.get(f"perf_test_{i}"))
        read_time = time.time() - start_time
        
        # Performance assertions
        assert write_time < 5.0, f"Cache writes took too long: {write_time:.2f}s"
        assert read_time < 2.0, f"Cache reads took too long: {read_time:.2f}s"
        
        # Calculate throughput
        write_throughput = 1000 / write_time
        read_throughput = 1000 / read_time
        
        print(f"Cache write throughput: {write_throughput:.1f} ops/sec")
        print(f"Cache read throughput: {read_throughput:.1f} ops/sec")
        
        assert write_throughput > 200, "Cache write throughput too low"
        assert read_throughput > 500, "Cache read throughput too low"
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_pipeline_concurrency(self):
        """Test pipeline performance under concurrent load"""
        pipeline = ProcessingPipeline(max_concurrent_tasks=4)
        await pipeline.start()
        
        try:
            # Submit multiple tasks concurrently
            task_count = 50
            start_time = time.time()
            
            tasks = []
            for i in range(task_count):
                task = PipelineTask(
                    stage=PipelineStage.VALIDATION,
                    data={"test_data": f"task_{i}"}
                )
                task_id = await pipeline.submit_task(task)
                tasks.append(task_id)
            
            # Wait for all tasks to complete
            completed_tasks = 0
            while completed_tasks < task_count:
                await asyncio.sleep(0.1)
                completed_tasks = len([
                    t for t in tasks 
                    if (await pipeline.get_task_status(t)) and 
                    (await pipeline.get_task_status(t)).is_complete
                ])
            
            total_time = time.time() - start_time
            throughput = task_count / total_time
            
            print(f"Pipeline throughput: {throughput:.1f} tasks/sec")
            print(f"Total time for {task_count} tasks: {total_time:.2f}s")
            
            # Performance assertions
            assert total_time < 30.0, f"Pipeline processing took too long: {total_time:.2f}s"
            assert throughput > 2.0, f"Pipeline throughput too low: {throughput:.1f} tasks/sec"
            
        finally:
            await pipeline.stop()
    
    @pytest.mark.slow
    def test_memory_usage_stability(self):
        """Test memory usage stability under load"""
        import psutil
        import gc
        
        process = psutil.Process()
        initial_memory = process.memory_info().rss
        
        # Perform memory-intensive operations
        cache_manager = get_cache_manager()
        
        for batch in range(10):
            # Create large objects
            large_data = [np.random.rand(1000, 1000) for _ in range(10)]
            
            # Cache them
            for i, data in enumerate(large_data):
                asyncio.run(cache_manager.set(f"large_data_{batch}_{i}", data.tolist()))
            
            # Force garbage collection
            gc.collect()
            
            current_memory = process.memory_info().rss
            memory_growth = current_memory - initial_memory
            
            # Check memory growth isn't excessive
            max_growth = 500 * 1024 * 1024  # 500MB
            if memory_growth > max_growth:
                pytest.fail(f"Excessive memory growth: {memory_growth / 1024 / 1024:.1f}MB")
        
        # Final memory check
        final_memory = process.memory_info().rss
        total_growth = final_memory - initial_memory
        
        print(f"Total memory growth: {total_growth / 1024 / 1024:.1f}MB")
        assert total_growth < 200 * 1024 * 1024, "Memory usage grew too much"

class TestStressTesting:
    """Stress testing for system limits"""
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_high_concurrent_requests(self):
        """Test system under high concurrent request load"""
        from fastapi.testclient import TestClient
        from backend.api.main import app
        
        client = TestClient(app)
        
        def make_request():
            """Make a single request"""
            start = time.time()
            response = client.get("/health")
            duration = time.time() - start
            return {
                "status_code": response.status_code,
                "duration": duration,
                "success": response.status_code == 200
            }
        
        # Run concurrent requests
        concurrent_requests = 100
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(make_request) for _ in range(concurrent_requests)]
            results = [future.result() for future in as_completed(futures)]
        
        # Analyze results
        success_count = sum(1 for r in results if r["success"])
        durations = [r["duration"] for r in results]
        
        success_rate = success_count / len(results)
        avg_duration = statistics.mean(durations)
        p95_duration = np.percentile(durations, 95)
        
        print(f"Success rate: {success_rate:.2%}")
        print(f"Average response time: {avg_duration:.3f}s")
        print(f"95th percentile: {p95_duration:.3f}s")
        
        # Performance assertions
        assert success_rate >= 0.95, f"Success rate too low: {success_rate:.2%}"
        assert avg_duration < 1.0, f"Average response time too high: {avg_duration:.3f}s"
        assert p95_duration < 2.0, f"95th percentile too high: {p95_duration:.3f}s"
    
    @pytest.mark.slow
    def test_large_file_processing(self, tmp_path):
        """Test processing of large files"""
        from processors.image_processor import ImageProcessor
        from PIL import Image
        
        # Create large test image
        large_image = Image.new('RGB', (4000, 4000), color='blue')
        large_image_path = tmp_path / "large_test.jpg"
        large_image.save(large_image_path, "JPEG", quality=95)
        
        processor = ImageProcessor()
        
        # Test feature extraction performance
        start_time = time.time()
        features = processor.extract_features(large_image_path, "phash")
        extraction_time = time.time() - start_time
        
        print(f"Large image feature extraction time: {extraction_time:.2f}s")
        
        # Performance assertions
        assert extraction_time < 10.0, f"Feature extraction too slow: {extraction_time:.2f}s"
        assert "hash" in features, "Feature extraction failed"
        
        # Test comparison performance
        start_time = time.time()
        result = processor.compare(large_image_path, large_image_path, "phash")
        comparison_time = time.time() - start_time
        
        print(f"Large image comparison time: {comparison_time:.2f}s")
        
        assert comparison_time < 15.0, f"Comparison too slow: {comparison_time:.2f}s"
        assert result.success is True, "Comparison failed"

class TestResourceLimits:
    """Test system behavior at resource limits"""
    
    @pytest.mark.slow
    def test_disk_space_handling(self, tmp_path):
        """Test handling of low disk space"""
        # This test would be more complex in a real scenario
        # Here we test the error handling when disk operations fail
        
        from core.cache import FileCache
        
        # Create cache with very limited space
        cache = FileCache(tmp_path, max_files=5)
        
        # Fill up the cache
        for i in range(10):
            asyncio.run(cache.set(f"key_{i}", f"value_{i}" * 1000))
        
        # Verify eviction occurred
        stats = cache.get_stats()
        assert stats["size"] <= 5, "Cache eviction not working"
        assert stats["evictions"] > 0, "No evictions recorded"
    
    @pytest.mark.slow
    def test_connection_pool_exhaustion(self):
        """Test database connection pool under stress"""
        from database.connection import get_database_manager
        from sqlalchemy.exc import TimeoutError as SQLTimeoutError
        
        db_manager = get_database_manager()
        
        # Try to exhaust connection pool
        sessions = []
        try:
            for i in range(20):  # Try to get more than pool size
                session = db_manager.get_session()
                sessions.append(session)
                
                # Verify we can still get connections up to limit
                if i < db_manager.config.database.pool_size:
                    assert session is not None
        
        except SQLTimeoutError:
            # Expected when pool is exhausted
            pass
        
        finally:
            # Clean up sessions
            for session in sessions:
                try:
                    session.close()
                except:
                    pass

class TestPerformanceRegression:
    """Tests to detect performance regressions"""
    
    @pytest.mark.slow
    def test_baseline_performance_metrics(self):
        """Establish baseline performance metrics"""
        from processors.image_processor import ImageProcessor
        from PIL import Image
        import tempfile
        
        # Create standard test image
        test_image = Image.new('RGB', (512, 512), color='green')
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
            test_image.save(tmp.name, "JPEG")
            
            processor = ImageProcessor()
            
            # Baseline timings for different algorithms
            algorithms = ["phash", "ssim", "histogram"]
            timings = {}
            
            for algorithm in algorithms:
                times = []
                for _ in range(5):  # Run multiple times for consistency
                    start = time.time()
                    processor.extract_features(tmp.name, algorithm)
                    duration = time.time() - start
                    times.append(duration)
                
                avg_time = statistics.mean(times)
                timings[algorithm] = avg_time
                
                print(f"{algorithm} average time: {avg_time:.3f}s")
            
            # Performance baselines (adjust based on your hardware)
            expected_times = {
                "phash": 0.1,    # Very fast
                "ssim": 0.5,     # Medium
                "histogram": 0.3  # Fast
            }
            
            for algorithm, expected in expected_times.items():
                actual = timings[algorithm]
                assert actual < expected * 2, f"{algorithm} too slow: {actual:.3f}s > {expected*2:.3f}s"
    
    def test_memory_leak_detection(self):
        """Test for memory leaks in repeated operations"""
        import psutil
        import gc
        
        process = psutil.Process()
        initial_memory = process.memory_info().rss
        
        # Perform operations that could leak memory
        cache_manager = get_cache_manager()
        
        for i in range(100):
            # Cache operations
            asyncio.run(cache_manager.set(f"leak_test_{i}", f"data_{i}"))
            asyncio.run(cache_manager.get(f"leak_test_{i}"))
            asyncio.run(cache_manager.delete(f"leak_test_{i}"))
            
            # Force garbage collection every 10 iterations
            if i % 10 == 0:
                gc.collect()
        
        # Final memory check
        final_memory = process.memory_info().rss
        memory_growth = final_memory - initial_memory
        
        # Allow some growth but not excessive
        max_acceptable_growth = 50 * 1024 * 1024  # 50MB
        assert memory_growth < max_acceptable_growth, f"Potential memory leak: {memory_growth / 1024 / 1024:.1f}MB growth"

if __name__ == "__main__":
    pytest.main(["-v", "--tb=short", __file__])