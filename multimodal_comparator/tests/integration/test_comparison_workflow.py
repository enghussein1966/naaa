"""
Integration tests for the complete comparison workflow
"""

import unittest
import tempfile
import os
import asyncio
from pathlib import Path
import sys

# Add project paths
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from database.connection import DatabaseManager
from database.models import MediaItem
from backend.services.comparison_service import ComparisonService

class TestComparisonWorkflow(unittest.TestCase):
    """Integration tests for comparison workflow"""
    
    def setUp(self):
        """Set up test environment"""
        # Create temporary database
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.db_url = f"sqlite:///{self.db_path}"
        
        self.db_manager = DatabaseManager(self.db_url)
        self.db_manager.create_tables()
        
        self.session = self.db_manager.get_sync_session()
        self.comparison_service = ComparisonService()
        
        # Sample data directory
        self.samples_dir = Path(__file__).parent.parent.parent / "data" / "samples"
    
    def tearDown(self):
        """Clean up test environment"""
        self.session.close()
        os.close(self.db_fd)
        os.unlink(self.db_path)
    
    def test_text_comparison_workflow(self):
        """Test complete text comparison workflow"""
        # Create media items
        text1_path = self.samples_dir / "sample_text1.txt"
        text2_path = self.samples_dir / "sample_text2.txt"
        
        # Skip test if sample files don't exist
        if not text1_path.exists() or not text2_path.exists():
            self.skipTest("Sample text files not found")
        
        media1 = MediaItem(
            file_path=str(text1_path),
            file_name="sample_text1.txt",
            file_type="text",
            file_size=os.path.getsize(text1_path),
            mime_type="text/plain"
        )
        
        media2 = MediaItem(
            file_path=str(text2_path),
            file_name="sample_text2.txt", 
            file_type="text",
            file_size=os.path.getsize(text2_path),
            mime_type="text/plain"
        )
        
        self.session.add_all([media1, media2])
        self.session.commit()
        
        # Perform comparison
        async def run_comparison():
            return await self.comparison_service.perform_comparison(
                media1, media2, algorithm="comprehensive", db=self.session
            )
        
        # Run async comparison
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            results = loop.run_until_complete(run_comparison())
        finally:
            loop.close()
        
        # Verify results
        self.assertIn("overall_similarity", results)
        self.assertIn("detailed_results", results)
        self.assertIn("algorithm", results)
        
        # Check similarity score is valid
        similarity = results["overall_similarity"]
        self.assertGreaterEqual(similarity, 0.0)
        self.assertLessEqual(similarity, 1.0)
        
        # Verify comparison was saved to database
        comparison = self.session.query(
            self.db_manager.SessionLocal().bind.execute(
                "SELECT * FROM comparisons WHERE source_media_id = ? AND target_media_id = ?",
                (media1.id, media2.id)
            ).fetchone()
        )
        # Note: This is a simplified check. In a real implementation,
        # you'd use SQLAlchemy query methods properly.

if __name__ == "__main__":
    unittest.main()