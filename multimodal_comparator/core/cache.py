"""
Advanced Caching System
Provides multi-layer caching for embeddings, results, and computational optimization
"""

import pickle
import hashlib
import json
import time
from typing import Any, Dict, Optional, Union, List
from pathlib import Path
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
import threading
from concurrent.futures import ThreadPoolExecutor
import asyncio

from core.config import get_config
from core.logging import get_logger
from core.exceptions import BaseAppException, ErrorCode

logger = get_logger(__name__)
config = get_config()

class CacheBackend(ABC):
    """Abstract cache backend interface"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Get value by key"""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value with optional TTL"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete key"""
        pass
    
    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        """Clear all cache"""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        pass

class MemoryCache(CacheBackend):
    """In-memory cache with LRU eviction"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._access_times: Dict[str, float] = {}
        self._lock = threading.RLock()
        self._stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0,
            "evictions": 0
        }
    
    async def get(self, key: str) -> Optional[Any]:
        with self._lock:
            if key not in self._cache:
                self._stats["misses"] += 1
                return None
            
            entry = self._cache[key]
            
            # Check TTL
            if entry["expires_at"] and time.time() > entry["expires_at"]:
                del self._cache[key]
                del self._access_times[key]
                self._stats["misses"] += 1
                return None
            
            # Update access time
            self._access_times[key] = time.time()
            self._stats["hits"] += 1
            return entry["value"]
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        with self._lock:
            # Calculate expiration
            expires_at = None
            if ttl or self.default_ttl:
                expires_at = time.time() + (ttl or self.default_ttl)
            
            # Evict if necessary
            if len(self._cache) >= self.max_size and key not in self._cache:
                self._evict_lru()
            
            # Store entry
            self._cache[key] = {
                "value": value,
                "expires_at": expires_at,
                "created_at": time.time()
            }
            self._access_times[key] = time.time()
            self._stats["sets"] += 1
            return True
    
    async def delete(self, key: str) -> bool:
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                del self._access_times[key]
                self._stats["deletes"] += 1
                return True
            return False
    
    async def exists(self, key: str) -> bool:
        with self._lock:
            return key in self._cache
    
    async def clear(self) -> bool:
        with self._lock:
            self._cache.clear()
            self._access_times.clear()
            return True
    
    def _evict_lru(self):
        """Evict least recently used item"""
        if not self._access_times:
            return
        
        lru_key = min(self._access_times.keys(), key=lambda k: self._access_times[k])
        del self._cache[lru_key]
        del self._access_times[lru_key]
        self._stats["evictions"] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            total_requests = self._stats["hits"] + self._stats["misses"]
            hit_rate = self._stats["hits"] / total_requests if total_requests > 0 else 0
            
            return {
                **self._stats,
                "size": len(self._cache),
                "max_size": self.max_size,
                "hit_rate": hit_rate,
                "memory_usage_estimate": self._estimate_memory_usage()
            }
    
    def _estimate_memory_usage(self) -> int:
        """Estimate memory usage in bytes"""
        return len(pickle.dumps(self._cache))

class FileCache(CacheBackend):
    """File-based cache with persistence"""
    
    def __init__(self, cache_dir: Path, max_files: int = 10000, default_ttl: int = 86400):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_files = max_files
        self.default_ttl = default_ttl
        self._lock = threading.RLock()
        self._stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0,
            "evictions": 0
        }
    
    def _get_file_path(self, key: str) -> Path:
        """Get file path for cache key"""
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.cache"
    
    def _get_metadata_path(self, key: str) -> Path:
        """Get metadata file path for cache key"""
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.meta"
    
    async def get(self, key: str) -> Optional[Any]:
        file_path = self._get_file_path(key)
        meta_path = self._get_metadata_path(key)
        
        with self._lock:
            if not file_path.exists() or not meta_path.exists():
                self._stats["misses"] += 1
                return None
            
            try:
                # Read metadata
                with open(meta_path, 'r') as f:
                    metadata = json.load(f)
                
                # Check TTL
                if metadata.get("expires_at") and time.time() > metadata["expires_at"]:
                    file_path.unlink(missing_ok=True)
                    meta_path.unlink(missing_ok=True)
                    self._stats["misses"] += 1
                    return None
                
                # Read value
                with open(file_path, 'rb') as f:
                    value = pickle.load(f)
                
                # Update access time
                metadata["last_accessed"] = time.time()
                with open(meta_path, 'w') as f:
                    json.dump(metadata, f)
                
                self._stats["hits"] += 1
                return value
                
            except Exception as e:
                logger.warning(f"Failed to read cache file {file_path}: {e}")
                file_path.unlink(missing_ok=True)
                meta_path.unlink(missing_ok=True)
                self._stats["misses"] += 1
                return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        file_path = self._get_file_path(key)
        meta_path = self._get_metadata_path(key)
        
        with self._lock:
            try:
                # Check if we need to evict
                if not file_path.exists() and self._count_files() >= self.max_files:
                    await self._evict_oldest()
                
                # Calculate expiration
                expires_at = None
                if ttl or self.default_ttl:
                    expires_at = time.time() + (ttl or self.default_ttl)
                
                # Write value
                with open(file_path, 'wb') as f:
                    pickle.dump(value, f)
                
                # Write metadata
                metadata = {
                    "key": key,
                    "created_at": time.time(),
                    "last_accessed": time.time(),
                    "expires_at": expires_at,
                    "size": file_path.stat().st_size
                }
                
                with open(meta_path, 'w') as f:
                    json.dump(metadata, f)
                
                self._stats["sets"] += 1
                return True
                
            except Exception as e:
                logger.error(f"Failed to write cache file {file_path}: {e}")
                file_path.unlink(missing_ok=True)
                meta_path.unlink(missing_ok=True)
                return False
    
    async def delete(self, key: str) -> bool:
        file_path = self._get_file_path(key)
        meta_path = self._get_metadata_path(key)
        
        with self._lock:
            deleted = False
            if file_path.exists():
                file_path.unlink()
                deleted = True
            if meta_path.exists():
                meta_path.unlink()
                deleted = True
            
            if deleted:
                self._stats["deletes"] += 1
            return deleted
    
    async def exists(self, key: str) -> bool:
        file_path = self._get_file_path(key)
        meta_path = self._get_metadata_path(key)
        return file_path.exists() and meta_path.exists()
    
    async def clear(self) -> bool:
        with self._lock:
            try:
                for file_path in self.cache_dir.glob("*.cache"):
                    file_path.unlink(missing_ok=True)
                for meta_path in self.cache_dir.glob("*.meta"):
                    meta_path.unlink(missing_ok=True)
                return True
            except Exception as e:
                logger.error(f"Failed to clear cache: {e}")
                return False
    
    def _count_files(self) -> int:
        """Count cache files"""
        return len(list(self.cache_dir.glob("*.cache")))
    
    async def _evict_oldest(self):
        """Evict oldest cache files"""
        meta_files = list(self.cache_dir.glob("*.meta"))
        if not meta_files:
            return
        
        # Find oldest file by last access time
        oldest_file = None
        oldest_time = float('inf')
        
        for meta_file in meta_files:
            try:
                with open(meta_file, 'r') as f:
                    metadata = json.load(f)
                
                last_accessed = metadata.get("last_accessed", 0)
                if last_accessed < oldest_time:
                    oldest_time = last_accessed
                    oldest_file = meta_file
                    
            except Exception as e:
                logger.warning(f"Failed to read metadata {meta_file}: {e}")
                continue
        
        if oldest_file:
            cache_file = oldest_file.with_suffix('.cache')
            oldest_file.unlink(missing_ok=True)
            cache_file.unlink(missing_ok=True)
            self._stats["evictions"] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            total_requests = self._stats["hits"] + self._stats["misses"]
            hit_rate = self._stats["hits"] / total_requests if total_requests > 0 else 0
            
            # Calculate total size
            total_size = sum(
                f.stat().st_size 
                for f in self.cache_dir.glob("*") 
                if f.is_file()
            )
            
            return {
                **self._stats,
                "size": self._count_files(),
                "max_files": self.max_files,
                "hit_rate": hit_rate,
                "total_size_bytes": total_size,
                "cache_dir": str(self.cache_dir)
            }

class CacheManager:
    """Main cache manager with multiple backends and smart routing"""
    
    def __init__(self):
        self.config = config.cache
        self._backends: Dict[str, CacheBackend] = {}
        self._initialize_backends()
        self._executor = ThreadPoolExecutor(max_workers=4)
    
    def _initialize_backends(self):
        """Initialize cache backends based on configuration"""
        # Memory cache for frequently accessed small items
        self._backends["memory"] = MemoryCache(
            max_size=1000,
            default_ttl=self.config.cache_ttl_hours * 3600
        )
        
        # File cache for embeddings and large objects
        cache_dir = config.cache_dir / "embeddings"
        self._backends["file"] = FileCache(
            cache_dir=cache_dir,
            max_files=self.config.max_cache_size_mb * 10,  # Estimate based on avg file size
            default_ttl=self.config.cache_ttl_hours * 3600
        )
        
        logger.info("Cache backends initialized")
    
    def _get_backend(self, key: str, value_size_hint: int = 0) -> CacheBackend:
        """Smart backend selection based on key and value characteristics"""
        
        # Large embeddings and binary data go to file cache
        if any(prefix in key for prefix in ["embedding:", "features:", "model:"]):
            return self._backends["file"]
        
        # Large values go to file cache
        if value_size_hint > 1024 * 1024:  # 1MB threshold
            return self._backends["file"]
        
        # Everything else goes to memory cache
        return self._backends["memory"]
    
    async def get(self, key: str, backend: Optional[str] = None) -> Optional[Any]:
        """Get value from cache with smart backend selection"""
        try:
            if backend:
                cache_backend = self._backends.get(backend)
                if not cache_backend:
                    logger.warning(f"Unknown cache backend: {backend}")
                    return None
                return await cache_backend.get(key)
            
            # Try memory first, then file
            for backend_name in ["memory", "file"]:
                cache_backend = self._backends[backend_name]
                value = await cache_backend.get(key)
                if value is not None:
                    return value
            
            return None
            
        except Exception as e:
            logger.error(f"Cache get failed for key {key}: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None, backend: Optional[str] = None) -> bool:
        """Set value in cache with smart backend selection"""
        try:
            if backend:
                cache_backend = self._backends.get(backend)
                if not cache_backend:
                    logger.warning(f"Unknown cache backend: {backend}")
                    return False
                return await cache_backend.set(key, value, ttl)
            
            # Estimate value size
            value_size = len(pickle.dumps(value))
            cache_backend = self._get_backend(key, value_size)
            
            return await cache_backend.set(key, value, ttl)
            
        except Exception as e:
            logger.error(f"Cache set failed for key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from all backends"""
        deleted = False
        for backend in self._backends.values():
            if await backend.delete(key):
                deleted = True
        return deleted
    
    async def clear_all(self) -> bool:
        """Clear all cache backends"""
        success = True
        for backend in self._backends.values():
            if not await backend.clear():
                success = False
        return success
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        stats = {}
        for name, backend in self._backends.items():
            stats[name] = backend.get_stats()
        
        # Calculate overall statistics
        total_hits = sum(s.get("hits", 0) for s in stats.values())
        total_misses = sum(s.get("misses", 0) for s in stats.values())
        total_requests = total_hits + total_misses
        overall_hit_rate = total_hits / total_requests if total_requests > 0 else 0
        
        return {
            "backends": stats,
            "overall": {
                "total_hits": total_hits,
                "total_misses": total_misses,
                "overall_hit_rate": overall_hit_rate,
                "enabled": self.config.enable_embedding_cache or self.config.enable_result_cache
            }
        }

# Global cache manager instance
_cache_manager: Optional[CacheManager] = None

def get_cache_manager() -> CacheManager:
    """Get global cache manager instance"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager

# Convenience functions
async def cache_get(key: str, backend: Optional[str] = None) -> Optional[Any]:
    """Get value from cache"""
    return await get_cache_manager().get(key, backend)

async def cache_set(key: str, value: Any, ttl: Optional[int] = None, backend: Optional[str] = None) -> bool:
    """Set value in cache"""
    return await get_cache_manager().set(key, value, ttl, backend)

async def cache_delete(key: str) -> bool:
    """Delete key from cache"""
    return await get_cache_manager().delete(key)

def cache_stats() -> Dict[str, Any]:
    """Get cache statistics"""
    return get_cache_manager().get_stats()

# Cache decorators for easy usage
def cached(ttl: Optional[int] = None, backend: Optional[str] = None, key_prefix: str = ""):
    """Decorator for caching function results"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Generate cache key
            key_data = {
                "func": func.__name__,
                "args": args,
                "kwargs": kwargs
            }
            key_hash = hashlib.sha256(json.dumps(key_data, sort_keys=True, default=str).encode()).hexdigest()
            cache_key = f"{key_prefix}{func.__name__}:{key_hash}"
            
            # Try to get from cache
            cached_result = await cache_get(cache_key, backend)
            if cached_result is not None:
                return cached_result
            
            # Execute function
            result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            
            # Cache result
            await cache_set(cache_key, result, ttl, backend)
            
            return result
        
        return wrapper
    return decorator