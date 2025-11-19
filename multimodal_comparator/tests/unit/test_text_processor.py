"""
Unit tests for text processing functionality
"""

import unittest
import sys
import os
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from processors.text_processor import TextProcessor, TextComparator

class TestTextProcessor(unittest.TestCase):
    """Test cases for TextProcessor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.processor = TextProcessor()
        
        # Sample texts for testing
        self.text1 = "This is a sample text for testing purposes."
        self.text2 = "This is another sample text for testing."
        self.text3 = "Completely different content about machine learning and AI."
    
    def test_preprocess_text(self):
        """Test text preprocessing"""
        text = "  This  is   a   test   text!  "
        processed = self.processor.preprocess_text(text)
        
        self.assertEqual(processed, "This is a test text!")
        self.assertNotIn("  ", processed)  # No double spaces
    
    def test_extract_sentence_embeddings(self):
        """Test sentence embedding extraction"""
        embedding = self.processor.extract_sentence_embeddings(self.text1)
        
        self.assertIsInstance(embedding, type(self.processor.sentence_transformer.encode([self.text1])[0]))
        self.assertTrue(len(embedding) > 0)
    
    def test_extract_statistical_features(self):
        """Test statistical feature extraction"""
        features = self.processor.extract_statistical_features(self.text1)
        
        required_features = [
            "character_count", "word_count", "sentence_count",
            "avg_word_length", "avg_sentence_length", "unique_words",
            "vocabulary_richness", "punctuation_density"
        ]
        
        for feature in required_features:
            self.assertIn(feature, features)
            self.assertIsInstance(features[feature], (int, float))

class TestTextComparator(unittest.TestCase):
    """Test cases for TextComparator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.comparator = TextComparator()
        
        # Sample texts
        self.similar_text1 = "The quick brown fox jumps over the lazy dog."
        self.similar_text2 = "A quick brown fox leaps over the lazy dog."
        self.different_text = "Machine learning is transforming technology."
    
    def test_semantic_similarity(self):
        """Test semantic similarity comparison"""
        # Similar texts should have high similarity
        similarity_high = self.comparator.compare_semantic_similarity(
            self.similar_text1, self.similar_text2
        )
        
        # Different texts should have lower similarity
        similarity_low = self.comparator.compare_semantic_similarity(
            self.similar_text1, self.different_text
        )
        
        self.assertGreater(similarity_high, similarity_low)
        self.assertGreaterEqual(similarity_high, 0.0)
        self.assertLessEqual(similarity_high, 1.0)
    
    def test_levenshtein_similarity(self):
        """Test Levenshtein distance similarity"""
        # Identical texts should have similarity of 1.0
        similarity_identical = self.comparator.compare_levenshtein_similarity(
            self.similar_text1, self.similar_text1
        )
        
        # Similar texts should have high similarity
        similarity_similar = self.comparator.compare_levenshtein_similarity(
            self.similar_text1, self.similar_text2
        )
        
        self.assertEqual(similarity_identical, 1.0)
        self.assertGreater(similarity_similar, 0.5)
    
    def test_jaccard_similarity(self):
        """Test Jaccard similarity"""
        similarity = self.comparator.compare_jaccard_similarity(
            self.similar_text1, self.similar_text2
        )
        
        self.assertGreaterEqual(similarity, 0.0)
        self.assertLessEqual(similarity, 1.0)
    
    def test_generate_diff(self):
        """Test diff generation"""
        diff_result = self.comparator.generate_diff(
            self.similar_text1, self.similar_text2
        )
        
        required_keys = ["unified_diff", "context_diff", "html_diff", "additions", "deletions"]
        for key in required_keys:
            self.assertIn(key, diff_result)

if __name__ == "__main__":
    unittest.main()