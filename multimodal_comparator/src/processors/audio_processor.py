"""
Audio processing and comparison algorithms
"""

import numpy as np
from typing import Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class AudioProcessor:
    """Processor for audio comparison algorithms"""
    
    def __init__(self):
        self.supported_algorithms = [
            "mfcc", "chroma", "spectral", "dtw"
        ]
    
    async def compare(
        self, 
        source_path: str, 
        target_path: str, 
        algorithm: str = "mfcc"
    ) -> Dict[str, Any]:
        """Compare two audio files using specified algorithm"""
        try:
            if algorithm not in self.supported_algorithms:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            source_path = Path(source_path)
            target_path = Path(target_path)
            
            if not source_path.exists() or not target_path.exists():
                raise FileNotFoundError("One or both audio files not found")
            
            if algorithm == "mfcc":
                return await self._mfcc_comparison(source_path, target_path)
            elif algorithm == "chroma":
                return await self._chroma_comparison(source_path, target_path)
            elif algorithm == "spectral":
                return await self._spectral_comparison(source_path, target_path)
            elif algorithm == "dtw":
                return await self._dtw_comparison(source_path, target_path)
            
        except Exception as e:
            logger.error(f"Audio comparison failed: {str(e)}")
            return {
                "similarity_score": 0.0,
                "error": str(e),
                "algorithm": algorithm
            }
    
    async def _mfcc_comparison(
        self, 
        source_path: Path, 
        target_path: Path
    ) -> Dict[str, Any]:
        """Compare audio files using MFCC features"""
        try:
            # This is a placeholder - in real implementation you would:
            # 1. Load audio files using librosa
            # 2. Extract MFCC features
            # 3. Compare feature vectors
            
            # Placeholder similarity calculation
            similarity_score = 0.7  # Mock similarity
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "mfcc",
                "details": {
                    "source_file": str(source_path.name),
                    "target_file": str(target_path.name),
                    "note": "MFCC comparison placeholder - requires librosa implementation"
                }
            }
            
        except Exception as e:
            raise Exception(f"MFCC comparison failed: {str(e)}")
    
    async def _chroma_comparison(
        self, 
        source_path: Path, 
        target_path: Path
    ) -> Dict[str, Any]:
        """Compare audio files using Chroma features"""
        try:
            # Placeholder implementation
            similarity_score = 0.6  # Mock similarity
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "chroma",
                "details": {
                    "source_file": str(source_path.name),
                    "target_file": str(target_path.name),
                    "note": "Chroma comparison placeholder - requires librosa implementation"
                }
            }
            
        except Exception as e:
            raise Exception(f"Chroma comparison failed: {str(e)}")
    
    async def _spectral_comparison(
        self, 
        source_path: Path, 
        target_path: Path
    ) -> Dict[str, Any]:
        """Compare audio files using spectral analysis"""
        try:
            # Placeholder implementation
            similarity_score = 0.65  # Mock similarity
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "spectral",
                "details": {
                    "source_file": str(source_path.name),
                    "target_file": str(target_path.name),
                    "note": "Spectral comparison placeholder - requires librosa implementation"
                }
            }
            
        except Exception as e:
            raise Exception(f"Spectral comparison failed: {str(e)}")
    
    async def _dtw_comparison(
        self, 
        source_path: Path, 
        target_path: Path
    ) -> Dict[str, Any]:
        """Compare audio files using Dynamic Time Warping"""
        try:
            # Placeholder implementation
            similarity_score = 0.8  # Mock similarity
            
            return {
                "similarity_score": float(similarity_score),
                "algorithm": "dtw",
                "details": {
                    "source_file": str(source_path.name),
                    "target_file": str(target_path.name),
                    "note": "DTW comparison placeholder - requires librosa and DTW implementation"
                }
            }
            
        except Exception as e:
            raise Exception(f"DTW comparison failed: {str(e)}")
    
    def get_supported_algorithms(self) -> list:
        """Get list of supported algorithms"""
        return self.supported_algorithms.copy()

class AudioComparator:
    """Handles audio comparison algorithms"""
    
    def __init__(self):
        self.processor = AudioProcessor()
    
    def compare_mfcc_similarity(self, audio1_path: str, audio2_path: str) -> float:
        """Compare audio files using MFCC features"""
        try:
            # Load audio files
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            # Extract MFCC features
            mfcc1 = self.processor.extract_mfcc_features(y1, sr1)
            mfcc2 = self.processor.extract_mfcc_features(y2, sr2)
            
            # Compute mean MFCC vectors
            mfcc1_mean = np.mean(mfcc1, axis=1)
            mfcc2_mean = np.mean(mfcc2, axis=1)
            
            # Compute cosine similarity
            similarity = cosine_similarity([mfcc1_mean], [mfcc2_mean])[0][0]
            
            return float(similarity)
        except Exception as e:
            logger.error(f"Error computing MFCC similarity: {str(e)}")
            raise
    
    def compare_chroma_similarity(self, audio1_path: str, audio2_path: str) -> float:
        """Compare audio files using chroma features"""
        try:
            # Load audio files
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            # Extract chroma features
            chroma1 = self.processor.extract_chroma_features(y1, sr1)
            chroma2 = self.processor.extract_chroma_features(y2, sr2)
            
            # Compute mean chroma vectors
            chroma1_mean = np.mean(chroma1, axis=1)
            chroma2_mean = np.mean(chroma2, axis=1)
            
            # Compute cosine similarity
            similarity = cosine_similarity([chroma1_mean], [chroma2_mean])[0][0]
            
            return float(similarity)
        except Exception as e:
            logger.error(f"Error computing chroma similarity: {str(e)}")
            raise
    
    def compare_dtw_similarity(self, audio1_path: str, audio2_path: str) -> Dict[str, float]:
        """Compare audio files using Dynamic Time Warping"""
        try:
            # Load audio files
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            # Extract MFCC features
            mfcc1 = self.processor.extract_mfcc_features(y1, sr1).T
            mfcc2 = self.processor.extract_mfcc_features(y2, sr2).T
            
            # Compute DTW distance
            distance, cost_matrix, acc_cost_matrix, path = dtw(
                mfcc1, mfcc2, dist=euclidean
            )
            
            # Normalize distance by path length
            normalized_distance = distance / len(path[0])
            
            # Convert to similarity (0-1 scale)
            similarity = 1.0 / (1.0 + normalized_distance)
            
            return {
                "dtw_similarity": float(similarity),
                "dtw_distance": float(distance),
                "normalized_distance": float(normalized_distance),
                "alignment_path_length": len(path[0])
            }
        except Exception as e:
            logger.error(f"Error computing DTW similarity: {str(e)}")
            raise
    
    def compare_spectral_similarity(self, audio1_path: str, audio2_path: str) -> Dict[str, float]:
        """Compare audio files using spectral features"""
        try:
            # Load audio files
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            # Extract spectral features
            spectral1 = self.processor.extract_spectral_features(y1, sr1)
            spectral2 = self.processor.extract_spectral_features(y2, sr2)
            
            similarities = {}
            
            for feature_name in spectral1.keys():
                # Compute mean values
                mean1 = np.mean(spectral1[feature_name])
                mean2 = np.mean(spectral2[feature_name])
                
                # Compute similarity (inverse of normalized absolute difference)
                max_val = max(mean1, mean2)
                if max_val > 0:
                    similarity = 1.0 - abs(mean1 - mean2) / max_val
                else:
                    similarity = 1.0
                
                similarities[f"{feature_name}_similarity"] = float(similarity)
            
            # Compute overall spectral similarity
            overall_similarity = np.mean(list(similarities.values()))
            similarities["overall_spectral_similarity"] = float(overall_similarity)
            
            return similarities
        except Exception as e:
            logger.error(f"Error computing spectral similarity: {str(e)}")
            raise
    
    def compare_tempo_similarity(self, audio1_path: str, audio2_path: str) -> Dict[str, float]:
        """Compare audio files based on tempo and rhythmic features"""
        try:
            # Load audio files
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            # Extract tempo features
            tempo1 = self.processor.extract_tempo_features(y1, sr1)
            tempo2 = self.processor.extract_tempo_features(y2, sr2)
            
            # Compare tempos
            tempo_diff = abs(tempo1["tempo"] - tempo2["tempo"])
            tempo_similarity = 1.0 / (1.0 + tempo_diff / 100.0)  # Normalize by 100 BPM
            
            # Compare beat counts (normalized by audio length)
            duration1 = len(y1) / sr1
            duration2 = len(y2) / sr2
            
            beat_density1 = tempo1["beat_count"] / duration1 if duration1 > 0 else 0
            beat_density2 = tempo2["beat_count"] / duration2 if duration2 > 0 else 0
            
            beat_density_diff = abs(beat_density1 - beat_density2)
            beat_density_similarity = 1.0 / (1.0 + beat_density_diff)
            
            return {
                "tempo_similarity": float(tempo_similarity),
                "beat_density_similarity": float(beat_density_similarity),
                "tempo1": float(tempo1["tempo"]),
                "tempo2": float(tempo2["tempo"]),
                "beat_density1": float(beat_density1),
                "beat_density2": float(beat_density2)
            }
        except Exception as e:
            logger.error(f"Error computing tempo similarity: {str(e)}")
            raise
    
    def compare_fingerprint_similarity(self, audio1_path: str, audio2_path: str) -> float:
        """Compare audio files using audio fingerprints"""
        try:
            # Load audio files
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            # Create fingerprints
            fingerprint1 = self.processor.create_audio_fingerprint(y1, sr1)
            fingerprint2 = self.processor.create_audio_fingerprint(y2, sr2)
            
            # Compute cosine similarity
            similarity = cosine_similarity([fingerprint1], [fingerprint2])[0][0]
            
            return float(similarity)
        except Exception as e:
            logger.error(f"Error computing fingerprint similarity: {str(e)}")
            raise
    
    def comprehensive_comparison(self, audio1_path: str, audio2_path: str) -> Dict[str, Any]:
        """Perform comprehensive audio comparison using multiple algorithms"""
        try:
            # Perform all comparisons
            results = {}
            
            # MFCC similarity
            results["mfcc_similarity"] = self.compare_mfcc_similarity(audio1_path, audio2_path)
            
            # Chroma similarity
            results["chroma_similarity"] = self.compare_chroma_similarity(audio1_path, audio2_path)
            
            # DTW similarity
            dtw_results = self.compare_dtw_similarity(audio1_path, audio2_path)
            results.update(dtw_results)
            
            # Spectral similarity
            spectral_results = self.compare_spectral_similarity(audio1_path, audio2_path)
            results.update(spectral_results)
            
            # Tempo similarity
            tempo_results = self.compare_tempo_similarity(audio1_path, audio2_path)
            results.update(tempo_results)
            
            # Fingerprint similarity
            results["fingerprint_similarity"] = self.compare_fingerprint_similarity(audio1_path, audio2_path)
            
            # Compute weighted overall similarity
            weights = {
                "mfcc_similarity": 0.25,
                "chroma_similarity": 0.2,
                "dtw_similarity": 0.2,
                "overall_spectral_similarity": 0.15,
                "tempo_similarity": 0.1,
                "fingerprint_similarity": 0.1
            }
            
            weighted_score = sum(
                results.get(key, 0) * weight 
                for key, weight in weights.items()
            )
            results["overall_similarity"] = weighted_score
            
            # Add metadata
            results["algorithm"] = "comprehensive_audio_comparison"
            results["audio1_path"] = audio1_path
            results["audio2_path"] = audio2_path
            
            # Extract audio metadata
            y1, sr1 = self.processor.load_audio(audio1_path)
            y2, sr2 = self.processor.load_audio(audio2_path)
            
            results["audio1_duration"] = float(len(y1) / sr1)
            results["audio2_duration"] = float(len(y2) / sr2)
            results["audio1_sample_rate"] = int(sr1)
            results["audio2_sample_rate"] = int(sr2)
            
            return results
        except Exception as e:
            logger.error(f"Error in comprehensive audio comparison: {str(e)}")
            raise
    
    def find_similar_audio(self, query_audio_path: str, dataset_paths: List[str], threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Find similar audio files in a dataset"""
        try:
            similar_audio = []
            
            for audio_path in dataset_paths:
                try:
                    # Compare using MFCC features (fast comparison)
                    similarity = self.compare_mfcc_similarity(query_audio_path, audio_path)
                    
                    if similarity >= threshold:
                        similar_audio.append({
                            "audio_path": audio_path,
                            "similarity_score": float(similarity)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing {audio_path}: {str(e)}")
                    continue
            
            # Sort by similarity score (descending)
            similar_audio.sort(key=lambda x: x["similarity_score"], reverse=True)
            
            return similar_audio
        except Exception as e:
            logger.error(f"Error finding similar audio: {str(e)}")
            raise