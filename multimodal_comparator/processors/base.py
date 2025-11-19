"""
Base Processor Architecture
Provides common functionality and interfaces for all media processors
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Tuple, Union
from pathlib import Path
import time
import hashlib
from dataclasses import dataclass
from enum import Enum
import numpy as np

from core.config import get_config
from core.logging import get_logger
from core.exceptions import ProcessingError, FeatureExtractionError, ComparisonError, ErrorCode

logger = get_logger(__name__)

class ProcessingMode(str, Enum):
    """Processing mode enumeration"""
    FAST = "fast"
    BALANCED = "balanced"
    COMPREHENSIVE = "comprehensive"

class AlgorithmType(str, Enum):
    """Algorithm type enumeration"""
    TRADITIONAL = "traditional"
    MACHINE_LEARNING = "machine_learning"
    DEEP_LEARNING = "deep_learning"

@dataclass
class ProcessingResult:
    """Standardized processing result"""
    success: bool
    similarity_score: Optional[float] = None
    confidence_score: Optional[float] = None
    processing_time_ms: Optional[float] = None
    algorithm_used: Optional[str] = None
    algorithm_version: Optional[str] = None
    features: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    warnings: Optional[List[str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "success": self.success,
            "similarity_score": self.similarity_score,
            "confidence_score": self.confidence_score,
            "processing_time_ms": self.processing_time_ms,
            "algorithm_used": self.algorithm_used,
            "algorithm_version": self.algorithm_version,
            "features": self.features,
            "metadata": self.metadata,
            "error_message": self.error_message,
            "warnings": self.warnings
        }

@dataclass
class AlgorithmInfo:
    """Algorithm information and metadata"""
    name: str
    description: str
    algorithm_type: AlgorithmType
    processing_mode: ProcessingMode
    version: str = "1.0.0"
    supports_confidence: bool = False
    supports_features: bool = False
    min_similarity: float = 0.0
    max_similarity: float = 1.0
    typical_processing_time_ms: Optional[float] = None
    memory_requirements_mb: Optional[float] = None
    gpu_accelerated: bool = False

class BaseProcessor(ABC):
    """Base class for all media processors"""
    
    def __init__(self):
        self.config = get_config()
        self.logger = get_logger(self.__class__.__name__)
        self._algorithms: Dict[str, AlgorithmInfo] = {}
        self._register_algorithms()
    
    @abstractmethod
    def _register_algorithms(self) -> None:
        """Register available algorithms for this processor"""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats"""
        pass
    
    @abstractmethod
    def _extract_features_impl(
        self,
        file_path: Union[str, Path],
        algorithm: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Implementation-specific feature extraction"""
        pass
    
    @abstractmethod
    def _compare_impl(
        self,
        source_path: Union[str, Path],
        target_path: Union[str, Path],
        algorithm: str,
        **kwargs
    ) -> ProcessingResult:
        """Implementation-specific comparison logic"""
        pass
    
    def register_algorithm(self, algorithm_id: str, info: AlgorithmInfo) -> None:
        """Register an algorithm with this processor"""
        self._algorithms[algorithm_id] = info
        self.logger.debug(f"Registered algorithm: {algorithm_id}")
    
    def get_algorithms(self) -> Dict[str, AlgorithmInfo]:
        """Get all registered algorithms"""
        return self._algorithms.copy()
    
    def get_algorithm_info(self, algorithm_id: str) -> Optional[AlgorithmInfo]:
        """Get information about a specific algorithm"""
        return self._algorithms.get(algorithm_id)
    
    def get_algorithms_by_mode(self, mode: ProcessingMode) -> List[str]:
        """Get algorithms filtered by processing mode"""
        return [\n            algo_id for algo_id, info in self._algorithms.items()\n            if info.processing_mode == mode\n        ]
    
    def get_fast_algorithms(self) -> List[str]:
        """Get fast algorithms"""
        return self.get_algorithms_by_mode(ProcessingMode.FAST)
    
    def get_comprehensive_algorithms(self) -> List[str]:
        """Get comprehensive algorithms"""
        return self.get_algorithms_by_mode(ProcessingMode.COMPREHENSIVE)
    
    def validate_file(self, file_path: Union[str, Path]) -> bool:
        """Validate if file can be processed"""
        try:
            path = Path(file_path)
            
            # Check if file exists
            if not path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Check file size
            file_size = path.stat().st_size
            if file_size > self.config.media.max_file_size:
                raise ValueError(f"File too large: {file_size} bytes")
            
            # Check file format
            if path.suffix.lower() not in self.get_supported_formats():
                raise ValueError(f"Unsupported format: {path.suffix}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"File validation failed: {str(e)}")
            return False
    
    def calculate_file_hash(self, file_path: Union[str, Path]) -> str:
        """Calculate SHA-256 hash of file"""
        try:
            hasher = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):\n                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception as e:
            self.logger.error(f"Failed to calculate file hash: {str(e)}")
            raise
    
    def extract_features(
        self,
        file_path: Union[str, Path],
        algorithm: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Extract features from a file"""
        start_time = time.time()
        
        try:
            # Validate inputs
            if not self.validate_file(file_path):
                raise FeatureExtractionError(
                    f"File validation failed for {file_path}",
                    file_path=str(file_path),
                    algorithm=algorithm
                )
            
            if algorithm not in self._algorithms:
                raise FeatureExtractionError(
                    f"Unknown algorithm: {algorithm}",
                    file_path=str(file_path),
                    algorithm=algorithm
                )
            
            self.logger.info(f"Extracting features from {file_path} using {algorithm}")
            
            # Extract features
            features = self._extract_features_impl(file_path, algorithm, **kwargs)
            
            # Add metadata
            processing_time = (time.time() - start_time) * 1000
            features.update({
                "algorithm": algorithm,
                "algorithm_version": self._algorithms[algorithm].version,
                "processing_time_ms": processing_time,
                "file_path": str(file_path),
                "file_hash": self.calculate_file_hash(file_path)
            })
            
            self.logger.info(f"Feature extraction completed in {processing_time:.2f}ms")
            return features
            
        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            self.logger.error(f"Feature extraction failed after {processing_time:.2f}ms: {str(e)}")
            
            if isinstance(e, FeatureExtractionError):
                raise
            else:
                raise FeatureExtractionError(
                    f"Feature extraction failed: {str(e)}",
                    file_path=str(file_path),
                    algorithm=algorithm,
                    cause=e
                )
    
    def compare(
        self,
        source_path: Union[str, Path],
        target_path: Union[str, Path],
        algorithm: Optional[str] = None,
        mode: Optional[ProcessingMode] = None,
        **kwargs
    ) -> ProcessingResult:
        """Compare two files"""
        start_time = time.time()
        
        try:
            # Auto-select algorithm if not specified
            if algorithm is None:
                algorithm = self._auto_select_algorithm(mode or ProcessingMode.BALANCED)
            
            # Validate inputs
            for path in [source_path, target_path]:
                if not self.validate_file(path):
                    raise ComparisonError(
                        f"File validation failed for {path}",
                        source_file=str(source_path),
                        target_file=str(target_path),
                        algorithm=algorithm
                    )
            
            if algorithm not in self._algorithms:
                raise ComparisonError(
                    f"Unknown algorithm: {algorithm}",
                    source_file=str(source_path),
                    target_file=str(target_path),
                    algorithm=algorithm
                )
            
            self.logger.info(f"Comparing {source_path} vs {target_path} using {algorithm}")
            
            # Perform comparison
            result = self._compare_impl(source_path, target_path, algorithm, **kwargs)
            
            # Add timing information
            processing_time = (time.time() - start_time) * 1000
            result.processing_time_ms = processing_time
            result.algorithm_used = algorithm
            result.algorithm_version = self._algorithms[algorithm].version
            
            self.logger.info(\n                f"Comparison completed in {processing_time:.2f}ms, "\n                f"similarity: {result.similarity_score:.3f}"\n            )
            
            return result
            
        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            self.logger.error(f"Comparison failed after {processing_time:.2f}ms: {str(e)}")
            
            if isinstance(e, (ComparisonError, ProcessingError)):
                raise
            else:
                raise ComparisonError(
                    f"Comparison failed: {str(e)}",
                    source_file=str(source_path),
                    target_file=str(target_path),
                    algorithm=algorithm,
                    cause=e
                )
    
    def _auto_select_algorithm(self, mode: ProcessingMode) -> str:
        """Auto-select best algorithm for given mode"""
        algorithms = self.get_algorithms_by_mode(mode)
        
        if not algorithms:
            # Fallback to any available algorithm
            algorithms = list(self._algorithms.keys())
        
        if not algorithms:
            raise ProcessingError(
                "No algorithms available",
                ErrorCode.PROCESSING_FAILED,
                processor=self.__class__.__name__
            )
        
        # For now, return the first available algorithm
        # In the future, this could be more sophisticated
        return algorithms[0]
    
    def batch_extract_features(
        self,
        file_paths: List[Union[str, Path]],
        algorithm: str,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Extract features from multiple files"""
        results = []
        
        for file_path in file_paths:
            try:
                features = self.extract_features(file_path, algorithm, **kwargs)
                results.append(features)
            except Exception as e:
                self.logger.error(f"Failed to extract features from {file_path}: {str(e)}")
                results.append({
                    "file_path": str(file_path),
                    "error": str(e),
                    "algorithm": algorithm
                })
        
        return results
    
    def batch_compare(
        self,
        file_pairs: List[Tuple[Union[str, Path], Union[str, Path]]],
        algorithm: Optional[str] = None,
        **kwargs
    ) -> List[ProcessingResult]:
        """Compare multiple file pairs"""
        results = []
        
        for source_path, target_path in file_pairs:
            try:
                result = self.compare(source_path, target_path, algorithm, **kwargs)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Failed to compare {source_path} vs {target_path}: {str(e)}")
                error_result = ProcessingResult(
                    success=False,
                    error_message=str(e),
                    algorithm_used=algorithm
                )
                results.append(error_result)
        
        return results
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processor statistics"""
        return {
            "processor_type": self.__class__.__name__,
            "supported_formats": self.get_supported_formats(),
            "available_algorithms": list(self._algorithms.keys()),
            "fast_algorithms": self.get_fast_algorithms(),
            "comprehensive_algorithms": self.get_comprehensive_algorithms()
        }