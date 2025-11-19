"""
Unit tests for database models and operations
"""

import unittest
import tempfile
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from database.models import Base, MediaItem, Comparison, MediaEmbedding
from database.connection import DatabaseManager

class TestDatabaseModels(unittest.TestCase):
    """Test cases for database models"""
    
    def setUp(self):
        """Set up test database"""
        # Create temporary database
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.db_url = f"sqlite:///{self.db_path}"
        
        # Create database manager
        self.db_manager = DatabaseManager(self.db_url)
        self.db_manager.create_tables()
        
        # Get session
        self.session = self.db_manager.get_sync_session()
    
    def tearDown(self):
        """Clean up test database"""
        self.session.close()
        os.close(self.db_fd)
        os.unlink(self.db_path)
    
    def test_media_item_creation(self):
        """Test MediaItem model"""
        media_item = MediaItem(
            file_path="/test/path/image.jpg",
            file_name="image.jpg",
            file_type="image",
            file_size=1024,
            mime_type="image/jpeg"
        )
        
        self.session.add(media_item)
        self.session.commit()
        
        # Retrieve and verify
        retrieved = self.session.query(MediaItem).filter_by(file_name="image.jpg").first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.file_name, "image.jpg")
        self.assertEqual(retrieved.file_type, "image")
    
    def test_media_item_metadata(self):
        """Test MediaItem metadata property"""
        media_item = MediaItem(
            file_path="/test/path/image.jpg",
            file_name="image.jpg",
            file_type="image",
            file_size=1024,
            mime_type="image/jpeg"
        )
        
        # Set metadata
        test_metadata = {"width": 800, "height": 600, "format": "JPEG"}
        media_item.metadata = test_metadata
        
        self.session.add(media_item)
        self.session.commit()
        
        # Retrieve and verify metadata
        retrieved = self.session.query(MediaItem).filter_by(file_name="image.jpg").first()
        self.assertEqual(retrieved.metadata, test_metadata)
    
    def test_comparison_creation(self):
        """Test Comparison model"""
        # Create media items first
        media1 = MediaItem(
            file_path="/test/path/image1.jpg",
            file_name="image1.jpg",
            file_type="image",
            file_size=1024,
            mime_type="image/jpeg"
        )
        
        media2 = MediaItem(
            file_path="/test/path/image2.jpg",
            file_name="image2.jpg",
            file_type="image",
            file_size=2048,
            mime_type="image/jpeg"
        )
        
        self.session.add_all([media1, media2])
        self.session.commit()
        
        # Create comparison
        comparison = Comparison(
            source_media_id=media1.id,
            target_media_id=media2.id,
            comparison_type="image",
            algorithm_used="clip",
            similarity_score=0.85
        )
        
        self.session.add(comparison)
        self.session.commit()
        
        # Retrieve and verify
        retrieved = self.session.query(Comparison).first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.similarity_score, 0.85)
        self.assertEqual(retrieved.algorithm_used, "clip")
    
    def test_comparison_results_property(self):
        """Test Comparison results property"""
        media1 = MediaItem(
            file_path="/test/path/image1.jpg",
            file_name="image1.jpg",
            file_type="image",
            file_size=1024,
            mime_type="image/jpeg"
        )
        
        media2 = MediaItem(
            file_path="/test/path/image2.jpg", 
            file_name="image2.jpg",
            file_type="image",
            file_size=2048,
            mime_type="image/jpeg"
        )
        
        self.session.add_all([media1, media2])
        self.session.commit()
        
        # Create comparison with results
        test_results = {
            "clip_similarity": 0.85,
            "ssim_similarity": 0.78,
            "overall": 0.82
        }
        
        comparison = Comparison(
            source_media_id=media1.id,
            target_media_id=media2.id,
            comparison_type="image",
            algorithm_used="comprehensive",
            similarity_score=0.82,
            results=test_results
        )
        
        self.session.add(comparison)
        self.session.commit()
        
        # Retrieve and verify results
        retrieved = self.session.query(Comparison).first()
        self.assertEqual(retrieved.results, test_results)
    
    def test_media_embedding_creation(self):
        """Test MediaEmbedding model"""
        # Create media item first
        media_item = MediaItem(
            file_path="/test/path/image.jpg",
            file_name="image.jpg",
            file_type="image",
            file_size=1024,
            mime_type="image/jpeg"
        )
        
        self.session.add(media_item)
        self.session.commit()
        
        # Create embedding
        import numpy as np
        test_embedding = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
        
        embedding = MediaEmbedding(
            media_item_id=media_item.id,
            embedding_type="clip",
            model_version="ViT-B/32",
            embedding_data=test_embedding.tobytes()
        )
        
        self.session.add(embedding)
        self.session.commit()
        
        # Retrieve and verify
        retrieved = self.session.query(MediaEmbedding).first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.embedding_type, "clip")
        self.assertEqual(retrieved.model_version, "ViT-B/32")

if __name__ == "__main__":
    unittest.main()