"""
Lazy model loader for better performance
"""
import os
import sys


# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


class LazyModelLoader:
    """Lazy loader for AI models to improve startup time"""
    
    def __init__(self):
        self._models = {}
        self._loaded = {}
    
    def get_model(self, model_name):
        """Get a model, loading it if necessary"""
        if model_name not in self._loaded:
            self._load_model(model_name)
            self._loaded[model_name] = True
        
        return self._models.get(model_name)
    
    def _load_model(self, model_name):
        """Load a specific model"""
        try:
            if model_name == 'basic_analyzer':
                # Import and initialize the main analyzer
                from main import MedicalAIAnalyzer
                self._models[model_name] = MedicalAIAnalyzer()
            else:
                print(f"Model {model_name} not found")
        except Exception as e:
            print(f"Error loading model {model_name}: {e}")
    
    def is_loaded(self, model_name):
        """Check if a model is loaded"""
        return self._loaded.get(model_name, False)


# Global model loader instance
model_loader = LazyModelLoader()