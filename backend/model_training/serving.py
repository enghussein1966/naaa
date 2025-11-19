import os
import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path
import time
from threading import Lock

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelCache:
    """Cache for loaded models to enable fast serving"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._lock = Lock()
        self._last_access: Dict[str, float] = {}
        self._cache_stats: Dict[str, int] = {}
    
    def get(self, model_key: str) -> Optional[Any]:
        """Get a model from cache"""
        with self._lock:
            if model_key in self._cache:
                self._last_access[model_key] = time.time()
                self._cache_stats[model_key] = (
                    self._cache_stats.get(model_key, 0) + 1
                )
                logger.debug(f"Cache hit for model: {model_key}")
                return self._cache[model_key]
            else:
                logger.debug(f"Cache miss for model: {model_key}")
                return None
    
    def put(self, model_key: str, model: Any) -> None:
        """Put a model in cache"""
        with self._lock:
            self._cache[model_key] = model
            self._last_access[model_key] = time.time()
            logger.info(f"Model cached: {model_key}")
    
    def remove(self, model_key: str) -> bool:
        """Remove a model from cache"""
        with self._lock:
            if model_key in self._cache:
                del self._cache[model_key]
                if model_key in self._last_access:
                    del self._last_access[model_key]
                logger.info(f"Model removed from cache: {model_key}")
                return True
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            return {
                "cache_size": len(self._cache),
                "access_stats": self._cache_stats.copy(),
                "last_access": self._last_access.copy()
            }
    
    def clear(self) -> None:
        """Clear the entire cache"""
        with self._lock:
            self._cache.clear()
            self._last_access.clear()
            self._cache_stats.clear()
            logger.info("Model cache cleared")


class ModelServingEngine:
    """Engine for serving trained models on demand"""
    
    def __init__(
        self, 
        model_registry_path: str = "models/model_registry.json"
    ):
        self.model_registry_path = Path(model_registry_path)
        self.cache = ModelCache()
        self._registry_cache: Optional[Dict[str, Any]] = None
        self._registry_last_modified: float = 0.0
    
    def _load_registry(self) -> Dict[str, Any]:
        """Load model registry with caching"""
        if not self.model_registry_path.exists():
            return {"models": {}, "active_models": {}}
        
        mtime = self.model_registry_path.stat().st_mtime
        if (self._registry_cache is None or 
                mtime > self._registry_last_modified):
            with open(self.model_registry_path, 'r') as f:
                self._registry_cache = json.load(f)
            self._registry_last_modified = float(mtime)
            logger.info("Model registry reloaded")
        
        # This should never happen due to the above logic, but satisfy the
        # type checker by providing a fallback
        return self._registry_cache or {"models": {}, "active_models": {}}
    
    def _load_model_artifact(self, artifact_path: str) -> Any:
        """
        Load a model artifact from disk.
        In a real implementation, this would load the actual ML model.
        """
        artifact_path_obj = Path(artifact_path)
        if not artifact_path_obj.exists():
            raise FileNotFoundError(
                f"Model artifact not found: {artifact_path}"
            )
        
        # For simulation, we'll just return a placeholder
        # In a real implementation, this would load the actual model
        model_placeholder = {
            "model_path": str(artifact_path),
            "loaded_at": time.time(),
            "type": "simulated_model"
        }
        
        logger.info(f"Loaded model artifact: {artifact_path}")
        return model_placeholder
    
    def get_active_model(self, model_name: str) -> Optional[Any]:
        """
        Get the currently active model for serving.
        Returns None if no active model is found.
        """
        try:
            registry = self._load_registry()
            
            # Check if model exists in active models
            if model_name not in registry["active_models"]:
                logger.warning(f"No active model found for: {model_name}")
                return None
            
            active_version = registry["active_models"][model_name]
            logger.info(f"Active version for {model_name}: {active_version}")
            
            # Check cache first
            model_key = f"{model_name}:{active_version}"
            cached_model = self.cache.get(model_key)
            if cached_model is not None:
                return cached_model
            
            # Find model metadata
            if model_name not in registry["models"]:
                logger.error(f"Model {model_name} not found in registry")
                return None
            
            model_metadata = None
            for model_entry in registry["models"][model_name]:
                if model_entry["version"] == active_version:
                    # Load metadata
                    metadata_path = model_entry["metadata_path"]
                    with open(metadata_path, 'r') as f:
                        model_metadata = json.load(f)
                    break
            
            if model_metadata is None:
                error_msg = (
                    f"Metadata not found for model {model_name} "
                    f"version {active_version}"
                )
                logger.error(error_msg)
                return None
            
            # Validate model artifact exists and is valid
            artifact_path = model_metadata["artifact_path"]
            if not os.path.exists(artifact_path):
                logger.error(f"Model artifact not found: {artifact_path}")
                return None
            
            # Load model artifact
            model = self._load_model_artifact(artifact_path)
            
            # Cache the model
            self.cache.put(model_key, model)
            
            return model
            
        except Exception as e:
            logger.error(f"Error loading active model {model_name}: {str(e)}")
            return None
    
    def serve_prediction(
        self, 
        model_name: str, 
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Serve a prediction using the active model.
        """
        # Get active model
        model = self.get_active_model(model_name)
        if model is None:
            # Fallback to last known good version
            warn_msg = (
                f"Active model {model_name} not available, "
                f"attempting fallback"
            )
            logger.warning(warn_msg)
            # In a real implementation, we would try to load a fallback model
            return {
                "error": f"Model {model_name} not available",
                "status": "error"
            }
        
        # Validate input data
        validation_result = self._validate_input(model, input_data)
        if not validation_result["valid"]:
            error_msg = (
                f"Input validation failed: {validation_result['reason']}"
            )
            return {
                "error": error_msg,
                "status": "error"
            }
        
        # Perform prediction
        try:
            # In a real implementation, this would:
            # 1. Preprocess input data according to model requirements
            # 2. Run inference on the model
            # 3. Post-process results
            # 4. Apply any necessary transformations
            
            # For simulation, we'll generate a mock prediction
            prediction = self._generate_mock_prediction(model_name, input_data)
            
            model_version = (
                model.get("model_path", "unknown").split("/")[-2] 
                if isinstance(model, dict) else "unknown"
            )
            
            return {
                "prediction": prediction,
                "model_version": model_version,
                "status": "success",
                "processing_time": 0.05  # Simulated processing time
            }
            
        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            return {
                "error": f"Prediction failed: {str(e)}",
                "status": "error"
            }
    
    def _validate_input(
        self, 
        model: Any, 
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate input data before prediction.
        """
        # In a real implementation, this would:
        # 1. Check schema compatibility
        # 2. Validate data ranges
        # 3. Check for required fields
        # 4. Normalize units if necessary
        
        # For simulation, we'll do basic validation
        if not isinstance(input_data, dict):
            return {
                "valid": False, 
                "reason": "Input data must be a dictionary"
            }
        
        # Simple validation - in real implementation, would be comprehensive
        return {"valid": True, "reason": "Validation passed"}
    
    def _generate_mock_prediction(
        self, 
        model_name: str, 
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a mock prediction for simulation purposes.
        """
        # In a real implementation, this would run actual model inference
        import random
        
        # Generate deterministic results based on model name and input
        seed = hash(f"{model_name}{str(input_data)}") % 10000
        random.seed(seed)
        
        if "xray" in model_name.lower():
            conditions = ["Normal", "Pneumonia", "Fracture", "Tumor"]
            probabilities = [random.random() for _ in conditions]
            total = sum(probabilities)
            probabilities = [p/total for p in probabilities]
            
            max_prob_idx = probabilities.index(max(probabilities))
            condition = conditions[max_prob_idx]
            confidence = max(probabilities)
            
            return {
                "condition": condition,
                "confidence": confidence,
                "probabilities": dict(zip(conditions, probabilities)),
                "explanation": (
                    "This is a simulated result. In a real implementation, "
                    "this would be generated by an actual ML model."
                )
            }
        elif "blood" in model_name.lower():
            return {
                "glucose_level": random.uniform(70, 140),
                "cholesterol": random.uniform(150, 250),
                "hemoglobin": random.uniform(12, 18),
                "risk_level": random.choice(["Low", "Medium", "High"]),
                "explanation": "This is a simulated blood test analysis."
            }
        else:
            return {
                "result": "Normal",
                "confidence": random.uniform(0.8, 0.99),
                "explanation": "This is a generic simulated result."
            }
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get model cache statistics.
        """
        return self.cache.get_stats()
    
    def warm_up_cache(self) -> None:
        """
        Pre-load active models into cache.
        """
        try:
            registry = self._load_registry()
            active_models = registry.get("active_models", {})
            
            for model_name, version in active_models.items():
                msg = f"Warming up cache for {model_name} version {version}"
                logger.info(msg)
                model = self.get_active_model(model_name)
                if model is None:
                    logger.warning(f"Failed to warm up cache for {model_name}")
            
            logger.info("Cache warm-up completed")
            
        except Exception as e:
            logger.error(f"Error during cache warm-up: {str(e)}")