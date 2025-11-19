"""
Enhanced Image Processing and Comparison
Provides comprehensive image analysis with multiple algorithms and optimizations
"""

import numpy as np
from typing import Dict, Any, Optional, List, Union, Tuple
from pathlib import Path
from PIL import Image, ImageStat
import cv2
from skimage.metrics import structural_similarity as ssim
import imagehash

from processors.base import BaseProcessor, AlgorithmInfo, ProcessingResult, ProcessingMode, AlgorithmType
from core.exceptions import FeatureExtractionError, ComparisonError

class ImageProcessor(BaseProcessor):
    """Enhanced processor for image comparison algorithms"""
    
    def __init__(self):
        super().__init__()
    
    def _register_algorithms(self) -> None:
        """Register available image comparison algorithms"""
        
        self.register_algorithm("phash", AlgorithmInfo(
            name="Perceptual Hash",
            description="Fast structural similarity using perceptual hashing",
            algorithm_type=AlgorithmType.TRADITIONAL,
            processing_mode=ProcessingMode.FAST,
            supports_confidence=True,
            typical_processing_time_ms=50
        ))
        
        self.register_algorithm("ssim", AlgorithmInfo(
            name="Structural Similarity Index",
            description="Structural similarity measurement",
            algorithm_type=AlgorithmType.TRADITIONAL,
            processing_mode=ProcessingMode.BALANCED,
            supports_confidence=True,
            typical_processing_time_ms=200
        ))
        
        self.register_algorithm("histogram", AlgorithmInfo(
            name="Color Histogram Comparison",
            description="Color distribution analysis using histograms",
            algorithm_type=AlgorithmType.TRADITIONAL,
            processing_mode=ProcessingMode.FAST,
            supports_confidence=True,
            typical_processing_time_ms=100
        ))
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported image formats"""
        return self.config.media.supported_image_formats
    
    def _load_image_safe(self, file_path: Union[str, Path]) -> Image.Image:
        """Safely load an image with error handling"""
        try:
            image = Image.open(file_path)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            return image
        except Exception as e:
            raise FeatureExtractionError(
                f"Failed to load image: {str(e)}",
                file_path=str(file_path)
            )
    
    def _extract_features_impl(
        self,
        file_path: Union[str, Path],
        algorithm: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Extract features using specified algorithm"""
        
        if algorithm == "phash":
            return self._extract_hash_features(file_path)
        elif algorithm == "ssim":
            return self._extract_ssim_features(file_path)
        elif algorithm == "histogram":
            return self._extract_histogram_features(file_path)
        else:
            raise FeatureExtractionError(
                f"Unknown algorithm: {algorithm}",
                file_path=str(file_path),
                algorithm=algorithm
            )
    
    def _extract_hash_features(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Extract perceptual hash features"""
        try:
            image = self._load_image_safe(file_path)
            hash_value = imagehash.phash(image)
            stats = ImageStat.Stat(image)
            
            return {
                "hash": str(hash_value),
                "hash_array": hash_value.hash.flatten().tolist(),
                "image_size": image.size,
                "mean_color": stats.mean,
                "stddev_color": stats.stddev
            }
        except Exception as e:
            raise FeatureExtractionError(
                f"Hash feature extraction failed: {str(e)}",
                file_path=str(file_path),
                cause=e
            )
    def _compare_impl(
        self,
        source_path: Union[str, Path],
        target_path: Union[str, Path],
        algorithm: str,
        **kwargs
    ) -> ProcessingResult:
        """Implementation-specific comparison logic"""
        
        try:
            if algorithm == "phash":
                return self._compare_hash(source_path, target_path)
            elif algorithm == "ssim":
                return self._compare_ssim(source_path, target_path)
            elif algorithm == "histogram":
                return self._compare_histogram(source_path, target_path)
            else:
                raise ComparisonError(
                    f"Unknown algorithm: {algorithm}",
                    source_file=str(source_path),
                    target_file=str(target_path),
                    algorithm=algorithm
                )
        except Exception as e:
            if isinstance(e, ComparisonError):
                raise
            else:
                raise ComparisonError(
                    f"Comparison failed: {str(e)}",
                    source_file=str(source_path),
                    target_file=str(target_path),
                    algorithm=algorithm,
                    cause=e
                )
    
    def _compare_hash(
        self,
        source_path: Union[str, Path],
        target_path: Union[str, Path]
    ) -> ProcessingResult:
        """Compare images using perceptual hashing"""
        try:
            source_image = self._load_image_safe(source_path)
            target_image = self._load_image_safe(target_path)
            
            source_hash = imagehash.phash(source_image)
            target_hash = imagehash.phash(target_image)
            
            hash_diff = source_hash - target_hash
            max_diff = 64  # Maximum possible difference for pHash
            similarity_score = max(0, (max_diff - hash_diff) / max_diff)
            
            # Calculate confidence
            source_stats = ImageStat.Stat(source_image)
            avg_std = np.mean(source_stats.stddev)
            confidence_score = min(1.0, avg_std / 50.0)
            
            return ProcessingResult(
                success=True,
                similarity_score=float(similarity_score),
                confidence_score=float(confidence_score),
                features={
                    "source_hash": str(source_hash),
                    "target_hash": str(target_hash),
                    "hash_difference": int(hash_diff)
                }
            )
        except Exception as e:
            raise ComparisonError(
                f"Hash comparison failed: {str(e)}",
                source_file=str(source_path),
                target_file=str(target_path),
                algorithm="phash",
                cause=e
            )
    
    def _extract_ssim_features(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Extract features for SSIM comparison"""
        try:
            image = self._load_image_safe(file_path)
            gray_image = image.convert('L')
            image_array = np.array(gray_image)
            
            return {
                "image_array": image_array.tolist(),
                "image_shape": image_array.shape,
                "mean_intensity": float(np.mean(image_array)),
                "std_intensity": float(np.std(image_array)),
                "original_size": image.size
            }
        except Exception as e:
            raise FeatureExtractionError(
                f"SSIM feature extraction failed: {str(e)}",
                file_path=str(file_path),
                algorithm="ssim",
                cause=e
            )
    
    def _extract_histogram_features(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Extract color histogram features"""
        try:
            image = self._load_image_safe(file_path)
            image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Calculate histograms for each channel
            hist_b = cv2.calcHist([image_cv], [0], None, [256], [0, 256])
            hist_g = cv2.calcHist([image_cv], [1], None, [256], [0, 256])
            hist_r = cv2.calcHist([image_cv], [2], None, [256], [0, 256])
            
            return {
                "histogram_blue": hist_b.flatten().tolist(),
                "histogram_green": hist_g.flatten().tolist(),
                "histogram_red": hist_r.flatten().tolist(),
                "image_size": image.size
            }
        except Exception as e:
            raise FeatureExtractionError(
                f"Histogram feature extraction failed: {str(e)}",
                file_path=str(file_path),
                algorithm="histogram",
                cause=e
            )
    
    def _compare_ssim(
        self,
        source_path: Union[str, Path],
        target_path: Union[str, Path]
    ) -> ProcessingResult:
        """Compare images using Structural Similarity Index"""
        try:
            source_image = self._load_image_safe(source_path)
            target_image = self._load_image_safe(target_path)
            
            # Convert to grayscale
            source_gray = np.array(source_image.convert('L'))
            target_gray = np.array(target_image.convert('L'))
            
            # Resize to same dimensions
            min_height = min(source_gray.shape[0], target_gray.shape[0])
            min_width = min(source_gray.shape[1], target_gray.shape[1])
            
            source_resized = cv2.resize(source_gray, (min_width, min_height))
            target_resized = cv2.resize(target_gray, (min_width, min_height))
            
            # Calculate SSIM
            similarity_score, diff_image = ssim(source_resized, target_resized, full=True)
            
            # Calculate confidence
            source_contrast = np.std(source_resized)
            confidence_score = min(1.0, source_contrast / 50.0)
            
            return ProcessingResult(
                success=True,
                similarity_score=float(similarity_score),
                confidence_score=float(confidence_score),
                features={
                    "mean_difference": float(np.mean(diff_image)),
                    "source_contrast": float(source_contrast)
                },
                metadata={
                    "resized_shape": (min_height, min_width)
                }
            )
        except Exception as e:
            raise ComparisonError(
                f"SSIM comparison failed: {str(e)}",
                source_file=str(source_path),
                target_file=str(target_path),
                algorithm="ssim",
                cause=e
            )
    
    def _compare_histogram(
        self,
        source_path: Union[str, Path],
        target_path: Union[str, Path]
    ) -> ProcessingResult:
        """Compare images using color histograms"""
        try:
            source_image = self._load_image_safe(source_path)
            target_image = self._load_image_safe(target_path)
            
            source_cv = cv2.cvtColor(np.array(source_image), cv2.COLOR_RGB2BGR)
            target_cv = cv2.cvtColor(np.array(target_image), cv2.COLOR_RGB2BGR)
            
            # Calculate histograms for each channel
            correlations = []
            for i in range(3):  # RGB channels
                source_hist = cv2.calcHist([source_cv], [i], None, [256], [0, 256])
                target_hist = cv2.calcHist([target_cv], [i], None, [256], [0, 256])
                correlation = cv2.compareHist(source_hist, target_hist, cv2.HISTCMP_CORREL)
                correlations.append(correlation)
            
            similarity_score = np.mean(correlations)
            
            # Calculate confidence based on histogram spread
            source_entropy = self._calculate_histogram_entropy(source_cv)
            confidence_score = min(1.0, source_entropy / 8.0)
            
            return ProcessingResult(
                success=True,
                similarity_score=float(max(0, similarity_score)),
                confidence_score=float(confidence_score),
                features={
                    "channel_correlations": [float(c) for c in correlations],
                    "source_entropy": float(source_entropy)
                }
            )
        except Exception as e:
            raise ComparisonError(
                f"Histogram comparison failed: {str(e)}",
                source_file=str(source_path),
                target_file=str(target_path),
                algorithm="histogram",
                cause=e
            )
    
    def _calculate_histogram_entropy(self, image_cv: np.ndarray) -> float:
        """Calculate histogram entropy for confidence estimation"""
        hist = cv2.calcHist([image_cv], [0, 1, 2], None, [16, 16, 16], [0, 256, 0, 256, 0, 256])
        hist = hist.flatten()
        hist = hist / hist.sum()  # Normalize
        hist = hist[hist > 0]  # Remove zeros
        return float(-np.sum(hist * np.log2(hist)))
    
    def get_supported_algorithms(self) -> list:
        """Get list of supported algorithms"""
        return list(self._algorithms.keys())