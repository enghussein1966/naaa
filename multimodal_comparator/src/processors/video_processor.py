"""
Video processing and comparison algorithms
"""

import numpy as np
from typing import Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class VideoProcessor:
    """Processor for video comparison algorithms"""
    
    def __init__(self):
        self.supported_algorithms = [
            "keyframes", "temporal"
        ]
    
    async def compare(
        self, 
        source_path: str, 
        target_path: str, 
        algorithm: str = "keyframes"
    ) -> Dict[str, Any]:
        """Compare two video files using specified algorithm"""
        try:
            if algorithm not in self.supported_algorithms:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            source_path = Path(source_path)
            target_path = Path(target_path)
            
            if not source_path.exists() or not target_path.exists():
                raise FileNotFoundError("One or both video files not found")
            
            if algorithm == "keyframes":
                return await self._keyframe_comparison(source_path, target_path)
            elif algorithm == "temporal":
                return await self._temporal_comparison(source_path, target_path)
            
        except Exception as e:
            logger.error(f"Video comparison failed: {str(e)}")
            return {
                "similarity_score": 0.0,
                "error": str(e),
                "algorithm": algorithm
            }
    
    async def _keyframe_comparison(
        self, 
        source_path: Path, 
        target_path: Path
    ) -> Dict[str, Any]:
        """Compare videos using keyframe extraction"""
        try:
            # Placeholder implementation
            # In real implementation, you would:
            # 1. Extract keyframes from both videos
            # 2. Compare keyframes using image comparison algorithms
            # 3. Calculate overall similarity
            
            similarity_score = 0.75  # Mock similarity
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "keyframes",
                "details": {
                    "source_file": str(source_path.name),
                    "target_file": str(target_path.name),
                    "note": "Keyframe comparison placeholder - requires OpenCV implementation"
                }
            }
            
        except Exception as e:
            raise Exception(f"Keyframe comparison failed: {str(e)}")
    
    async def _temporal_comparison(
        self, 
        source_path: Path, 
        target_path: Path
    ) -> Dict[str, Any]:
        """Compare videos using temporal analysis"""
        try:
            # Placeholder implementation
            similarity_score = 0.6  # Mock similarity
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "temporal",
                "details": {
                    "source_file": str(source_path.name),
                    "target_file": str(target_path.name),
                    "note": "Temporal comparison placeholder - requires video analysis implementation"
                }
            }
            
        except Exception as e:
            raise Exception(f"Temporal comparison failed: {str(e)}")
    
    def get_supported_algorithms(self) -> list:
        """Get list of supported algorithms"""
        return self.supported_algorithms.copy()

class VideoComparator:
    """Handles video comparison algorithms"""
    
    def __init__(self):
        self.processor = VideoProcessor()
    
    def compare_keyframe_similarity(self, video1_path: str, video2_path: str) -> Dict[str, float]:
        """Compare videos using keyframe similarity"""
        try:
            # Extract keyframes
            keyframes1 = self.processor.extract_keyframes(video1_path)
            keyframes2 = self.processor.extract_keyframes(video2_path)
            
            if not keyframes1 or not keyframes2:
                return {"keyframe_similarity": 0.0}
            
            # Compare keyframes using image comparison
            similarities = []
            
            # Compare each keyframe from video1 with best match from video2
            for kf1 in keyframes1:
                best_similarity = 0.0
                
                for kf2 in keyframes2:
                    # Convert numpy arrays to PIL Images for comparison
                    from PIL import Image
                    img1 = Image.fromarray(kf1)
                    img2 = Image.fromarray(kf2)
                    
                    # Use perceptual hash for speed
                    similarity = self.processor.image_comparator.compare_perceptual_hash(img1, img2)
                    best_similarity = max(best_similarity, similarity)
                
                similarities.append(best_similarity)
            
            # Average similarity
            avg_similarity = np.mean(similarities) if similarities else 0.0
            
            return {
                "keyframe_similarity": float(avg_similarity),
                "keyframes_compared": len(similarities),
                "video1_keyframes": len(keyframes1),
                "video2_keyframes": len(keyframes2)
            }
            
        except Exception as e:
            logger.error(f"Error comparing keyframe similarity: {str(e)}")
            raise
    
    def compare_temporal_alignment(self, video1_path: str, video2_path: str) -> Dict[str, float]:
        """Compare videos using temporal alignment"""
        try:
            # Get video metadata
            meta1 = self.processor.get_video_metadata(video1_path)
            meta2 = self.processor.get_video_metadata(video2_path)
            
            # Compare durations
            duration1 = meta1.get("duration", 0)
            duration2 = meta2.get("duration", 0)
            
            if duration1 == 0 or duration2 == 0:
                duration_similarity = 0.0
            else:
                duration_diff = abs(duration1 - duration2)
                max_duration = max(duration1, duration2)
                duration_similarity = 1.0 - (duration_diff / max_duration)
            
            # Compare frame rates
            fps1 = meta1.get("fps", 0)
            fps2 = meta2.get("fps", 0)
            
            if fps1 == 0 or fps2 == 0:
                fps_similarity = 0.0
            else:
                fps_diff = abs(fps1 - fps2)
                max_fps = max(fps1, fps2)
                fps_similarity = 1.0 - (fps_diff / max_fps)
            
            # Compare resolutions
            res1 = meta1.get("width", 0) * meta1.get("height", 0)
            res2 = meta2.get("width", 0) * meta2.get("height", 0)
            
            if res1 == 0 or res2 == 0:
                resolution_similarity = 0.0
            else:
                res_diff = abs(res1 - res2)
                max_res = max(res1, res2)
                resolution_similarity = 1.0 - (res_diff / max_res)
            
            return {
                "duration_similarity": float(duration_similarity),
                "fps_similarity": float(fps_similarity),
                "resolution_similarity": float(resolution_similarity),
                "temporal_alignment": float((duration_similarity + fps_similarity) / 2)
            }
            
        except Exception as e:
            logger.error(f"Error comparing temporal alignment: {str(e)}")
            raise
    
    def comprehensive_comparison(self, video1_path: str, video2_path: str) -> Dict[str, Any]:
        """Perform comprehensive video comparison"""
        try:
            results = {}
            
            # Keyframe comparison
            keyframe_results = self.compare_keyframe_similarity(video1_path, video2_path)
            results.update(keyframe_results)
            
            # Temporal alignment comparison
            temporal_results = self.compare_temporal_alignment(video1_path, video2_path)
            results.update(temporal_results)
            
            # Calculate overall similarity
            weights = {
                "keyframe_similarity": 0.7,
                "temporal_alignment": 0.3
            }
            
            weighted_score = sum(
                results.get(key, 0) * weight 
                for key, weight in weights.items()
            )
            results["overall_similarity"] = weighted_score
            
            # Add metadata
            results["algorithm"] = "comprehensive_video_comparison"
            results["video1_path"] = video1_path
            results["video2_path"] = video2_path
            
            # Add video metadata
            meta1 = self.processor.get_video_metadata(video1_path)
            meta2 = self.processor.get_video_metadata(video2_path)
            results["video1_metadata"] = meta1
            results["video2_metadata"] = meta2
            
            return results
            
        except Exception as e:
            logger.error(f"Error in comprehensive video comparison: {str(e)}")
            raise
    
    def find_similar_videos(self, query_video_path: str, dataset_paths: List[str], threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Find similar videos in a dataset"""
        try:
            similar_videos = []
            
            for video_path in dataset_paths:
                try:
                    # Use keyframe comparison for speed
                    result = self.compare_keyframe_similarity(query_video_path, video_path)
                    similarity = result.get("keyframe_similarity", 0.0)
                    
                    if similarity >= threshold:
                        similar_videos.append({
                            "video_path": video_path,
                            "similarity_score": float(similarity)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing {video_path}: {str(e)}")
                    continue
            
            # Sort by similarity score (descending)
            similar_videos.sort(key=lambda x: x["similarity_score"], reverse=True)
            
            return similar_videos
            
        except Exception as e:
            logger.error(f"Error finding similar videos: {str(e)}")
            raise