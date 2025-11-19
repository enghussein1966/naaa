"""
Text processing and comparison algorithms
"""

import numpy as np
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging
import re
from difflib import SequenceMatcher
import math

logger = logging.getLogger(__name__)

class TextProcessor:
    """Processor for text comparison algorithms"""
    
    def __init__(self):
        self.supported_algorithms = [
            "levenshtein", "jaccard", "tfidf", "sentence_transformer"
        ]
    
    async def compare(
        self, 
        source_path: str, 
        target_path: str, 
        algorithm: str = "levenshtein"
    ) -> Dict[str, Any]:
        """Compare two text files using specified algorithm"""
        try:
            if algorithm not in self.supported_algorithms:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            source_path = Path(source_path)
            target_path = Path(target_path)
            
            if not source_path.exists() or not target_path.exists():
                raise FileNotFoundError("One or both text files not found")
            
            # Read text files
            source_text = self._read_text_file(source_path)
            target_text = self._read_text_file(target_path)
            
            if algorithm == "levenshtein":
                return await self._levenshtein_comparison(source_text, target_text)
            elif algorithm == "jaccard":
                return await self._jaccard_comparison(source_text, target_text)
            elif algorithm == "tfidf":
                return await self._tfidf_comparison(source_text, target_text)
            elif algorithm == "sentence_transformer":
                return await self._sentence_transformer_comparison(source_text, target_text)
            
        except Exception as e:
            logger.error(f"Text comparison failed: {str(e)}")
            return {
                "similarity_score": 0.0,
                "error": str(e),
                "algorithm": algorithm
            }
    
    def _read_text_file(self, file_path: Path) -> str:
        """Read text file with encoding detection"""
        try:
            # Try UTF-8 first
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                # Try with latin-1 encoding
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception:
                # Try with errors='ignore'
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
    
    async def _levenshtein_comparison(
        self, 
        source_text: str, 
        target_text: str
    ) -> Dict[str, Any]:
        """Compare texts using Levenshtein distance"""
        try:
            # Calculate Levenshtein distance
            distance = self._levenshtein_distance(source_text, target_text)
            max_len = max(len(source_text), len(target_text))
            
            # Convert to similarity score (0-1)
            similarity_score = 1 - (distance / max_len) if max_len > 0 else 1.0
            
            # Calculate additional metrics
            source_words = source_text.split()
            target_words = target_text.split()
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "levenshtein",
                "distance": int(distance),
                "details": {
                    "source_length": len(source_text),
                    "target_length": len(target_text),
                    "source_words": len(source_words),
                    "target_words": len(target_words),
                    "max_length": max_len
                }
            }
            
        except Exception as e:
            raise Exception(f"Levenshtein comparison failed: {str(e)}")
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    async def _jaccard_comparison(
        self, 
        source_text: str, 
        target_text: str
    ) -> Dict[str, Any]:
        """Compare texts using Jaccard similarity"""
        try:
            # Tokenize texts
            source_words = set(self._tokenize(source_text.lower()))
            target_words = set(self._tokenize(target_text.lower()))
            
            # Calculate Jaccard similarity
            intersection = len(source_words.intersection(target_words))
            union = len(source_words.union(target_words))
            
            similarity_score = intersection / union if union > 0 else 0.0
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "jaccard",
                "intersection_size": intersection,
                "union_size": union,
                "details": {
                    "source_unique_words": len(source_words),
                    "target_unique_words": len(target_words),
                    "common_words": intersection,
                    "total_unique_words": union
                }
            }
            
        except Exception as e:
            raise Exception(f"Jaccard comparison failed: {str(e)}")
    
    async def _tfidf_comparison(
        self, 
        source_text: str, 
        target_text: str
    ) -> Dict[str, Any]:
        """Compare texts using TF-IDF vectors"""
        try:
            # Tokenize and clean texts
            source_tokens = self._tokenize(source_text.lower())
            target_tokens = self._tokenize(target_text.lower())
            
            # Create vocabulary
            all_tokens = list(set(source_tokens + target_tokens))
            vocab_size = len(all_tokens)
            
            if vocab_size == 0:
                return {
                    "similarity_score": 0.0,
                    "algorithm": "tfidf",
                    "error": "No tokens found in texts"
                }
            
            # Calculate TF-IDF vectors
            source_tfidf = self._calculate_tfidf(source_tokens, all_tokens, [source_tokens, target_tokens])
            target_tfidf = self._calculate_tfidf(target_tokens, all_tokens, [source_tokens, target_tokens])
            
            # Calculate cosine similarity
            similarity_score = self._cosine_similarity(source_tfidf, target_tfidf)
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "tfidf",
                "details": {
                    "vocabulary_size": vocab_size,
                    "source_tokens": len(source_tokens),
                    "target_tokens": len(target_tokens),
                    "source_unique_tokens": len(set(source_tokens)),
                    "target_unique_tokens": len(set(target_tokens))
                }
            }
            
        except Exception as e:
            raise Exception(f"TF-IDF comparison failed: {str(e)}")
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        # Remove punctuation and split
        text = re.sub(r'[^\w\s]', ' ', text)
        tokens = text.split()
        # Filter out very short tokens
        return [token for token in tokens if len(token) > 1]
    
    def _calculate_tfidf(self, tokens: List[str], vocabulary: List[str], all_documents: List[List[str]]) -> np.ndarray:
        """Calculate TF-IDF vector for tokens"""
        tfidf = np.zeros(len(vocabulary))
        token_counts = {token: tokens.count(token) for token in set(tokens)}
        
        for i, word in enumerate(vocabulary):
            if word in token_counts:
                # Calculate TF (term frequency)
                tf = token_counts[word] / len(tokens)
                
                # Calculate IDF (inverse document frequency)
                doc_count = sum(1 for doc in all_documents if word in doc)
                idf = math.log(len(all_documents) / doc_count) if doc_count > 0 else 0
                
                tfidf[i] = tf * idf
        
        return tfidf
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    async def _sentence_transformer_comparison(
        self, 
        source_text: str, 
        target_text: str
    ) -> Dict[str, Any]:
        """Compare texts using Sentence Transformers"""
        try:
            # This would require sentence-transformers library
            # Placeholder implementation using sequence matcher
            
            matcher = SequenceMatcher(None, source_text, target_text)
            similarity_score = matcher.ratio()
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "sentence_transformer_placeholder",
                "details": {
                    "source_length": len(source_text),
                    "target_length": len(target_text),
                    "note": "Using SequenceMatcher as placeholder for Sentence Transformers"
                }
            }
            
        except Exception as e:
            raise Exception(f"Sentence transformer comparison failed: {str(e)}")
    
    def get_supported_algorithms(self) -> List[str]:
        """Get list of supported algorithms"""
        return self.supported_algorithms.copy()