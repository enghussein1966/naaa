"""
Video processing completion - update video processor import in comparison service
"""

# Update the comparison service to properly import video processor
import sys
from pathlib import Path

# Read the comparison service file
service_file = Path(__file__).parent.parent / "backend" / "services" / "comparison_service.py"

if service_file.exists():
    with open(service_file, 'r') as f:
        content = f.read()
    
    # Update the import line
    updated_content = content.replace(
        "# from ..processors.video_processor import VideoComparator  # Will implement later",
        "from ...src.processors.video_processor import VideoComparator"
    )
    
    # Update the initialization
    updated_content = updated_content.replace(
        "        # self.video_comparator = VideoComparator()  # Will implement later",
        "        self.video_comparator = VideoComparator()"
    )
    
    # Update the comparison method
    updated_content = updated_content.replace(
        """    async def _compare_videos(
        self, 
        source_media: MediaItem, 
        target_media: MediaItem, 
        algorithm: Optional[str] = None
    ) -> Dict[str, Any]:
        \"\"\"Compare two video files\"\"\"
        
        # TODO: Implement video comparison
        # For now, return placeholder results
        return {
            "algorithm": "video_placeholder",
            "overall_similarity": 0.5,
            "detailed_results": {
                "note": "Video comparison not yet implemented"
            }
        }""",
        """    async def _compare_videos(
        self, 
        source_media: MediaItem, 
        target_media: MediaItem, 
        algorithm: Optional[str] = None
    ) -> Dict[str, Any]:
        \"\"\"Compare two video files\"\"\"
        
        if algorithm == "fast":
            # Fast comparison using keyframe similarity
            result = self.video_comparator.compare_keyframe_similarity(
                source_media.file_path, 
                target_media.file_path
            )
            
            return {
                "algorithm": "keyframe_similarity",
                "overall_similarity": result.get("keyframe_similarity", 0.0),
                "detailed_results": result
            }
        
        else:
            # Comprehensive comparison (default)
            return self.video_comparator.comprehensive_comparison(
                source_media.file_path, 
                target_media.file_path
            )"""
    )
    
    with open(service_file, 'w') as f:
        f.write(updated_content)
    
    print("Updated comparison service to include video processing")
else:
    print("Comparison service file not found")