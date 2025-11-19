#!/usr/bin/env python3
"""
Model Manager for Medical AI System
مدير النماذج لنظام الذكاء الاصطناعي الطبي
"""

import os
import json
import pickle
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime, timedelta
from pathlib import Path
import logging
from dataclasses import dataclass, asdict
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
import warnings
warnings.filterwarnings('ignore')

@dataclass
class ModelInfo:
    """Model information"""
    name: str
    type: str  # 'classification', 'regression', 'clustering'
    algorithm: str
    version: str
    created_at: str
    last_trained: str
    performance: Dict[str, float]
    features: List[str]
    target: str
    model_path: str
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

@dataclass
class TrainingConfig:
    """Training configuration"""
    test_size: float = 0.2
    random_state: int = 42
    cv_folds: int = 5
    scoring: str = 'accuracy'
    validation_split: float = 0.1
    early_stopping: bool = True
    patience: int = 10

class ModelManager:
    """Advanced model management system"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.logger = logging.getLogger('model_manager')
        self.config = config or {}
        self.models = {}
        self.model_registry = {}
        self.training_config = TrainingConfig()
        
        # Initialize model directories
        self._setup_directories()
        
        # Load existing models
        self._load_models()
    
    def _setup_directories(self):
        """Setup model directories"""
        directories = [
            'models',
            'models/trained',
            'models/archived',
            'models/temp',
            'models/checkpoints'
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _load_models(self):
        """Load existing models from disk"""
        models_dir = Path('models/trained')
        
        if models_dir.exists():
            for model_file in models_dir.glob('*.pkl'):
                try:
                    model_info = self._load_model_info(model_file.stem)
                    if model_info:
                        self.models[model_info.name] = model_info
                        self.logger.info(f"Loaded model: {model_info.name}")
                except Exception as e:
                    self.logger.error(f"Failed to load model {model_file.stem}: {e}")
    
    def _load_model_info(self, model_name: str) -> Optional[ModelInfo]:
        """Load model information from file"""
        info_file = Path(f'models/trained/{model_name}_info.json')
        
        if info_file.exists():
            try:
                with open(info_file, 'r') as f:
                    data = json.load(f)
                return ModelInfo(**data)
            except Exception as e:
                self.logger.error(f"Failed to load model info for {model_name}: {e}")
        
        return None
    
    def _save_model_info(self, model_info: ModelInfo):
        """Save model information to file"""
        info_file = Path(f'models/trained/{model_info.name}_info.json')
        
        try:
            with open(info_file, 'w') as f:
                json.dump(asdict(model_info), f, indent=2, default=str)
        except Exception as e:
            self.logger.error(f"Failed to save model info for {model_info.name}: {e}")
    
    def register_model(self, name: str, model_class: Callable, model_type: str, 
                      algorithm: str, **kwargs):
        """Register a new model class"""
        self.model_registry[name] = {
            'class': model_class,
            'type': model_type,
            'algorithm': algorithm,
            'kwargs': kwargs
        }
        self.logger.info(f"Registered model: {name}")
    
    def train_model(self, model_name: str, X: pd.DataFrame, y: pd.Series, 
                   config: TrainingConfig = None) -> ModelInfo:
        """Train a model"""
        if model_name not in self.model_registry:
            raise ValueError(f"Model '{model_name}' not registered")
        
        config = config or self.training_config
        
        try:
            self.logger.info(f"Training model: {model_name}")
            
            # Get model class
            model_class = self.model_registry[model_name]['class']
            model_kwargs = self.model_registry[model_name]['kwargs']
            
            # Create model instance
            model = model_class(**model_kwargs)
            
            # Prepare data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=config.test_size, random_state=config.random_state
            )
            
            # Scale features if needed
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Train model
            start_time = datetime.now()
            model.fit(X_train_scaled, y_train)
            training_time = (datetime.now() - start_time).total_seconds()
            
            # Evaluate model
            y_pred = model.predict(X_test_scaled)
            performance = self._evaluate_model(y_test, y_pred, model, X_test_scaled)
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train_scaled, y_train, 
                                      cv=config.cv_folds, scoring=config.scoring)
            performance['cv_mean'] = cv_scores.mean()
            performance['cv_std'] = cv_scores.std()
            performance['training_time'] = training_time
            
            # Create model info
            model_info = ModelInfo(
                name=model_name,
                type=self.model_registry[model_name]['type'],
                algorithm=self.model_registry[model_name]['algorithm'],
                version='1.0.0',
                created_at=datetime.now().isoformat(),
                last_trained=datetime.now().isoformat(),
                performance=performance,
                features=list(X.columns),
                target=y.name if hasattr(y, 'name') else 'target',
                model_path=f'models/trained/{model_name}.pkl',
                metadata={
                    'scaler_path': f'models/trained/{model_name}_scaler.pkl',
                    'training_samples': len(X_train),
                    'test_samples': len(X_test),
                    'feature_count': len(X.columns)
                }
            )
            
            # Save model and scaler
            self._save_model(model, model_name)
            self._save_scaler(scaler, model_name)
            
            # Save model info
            self._save_model_info(model_info)
            
            # Store in memory
            self.models[model_name] = model_info
            
            self.logger.info(f"Model {model_name} trained successfully")
            return model_info
            
        except Exception as e:
            self.logger.error(f"Failed to train model {model_name}: {e}")
            raise
    
    def _evaluate_model(self, y_true: pd.Series, y_pred: np.ndarray, 
                       model: Any, X_test: np.ndarray) -> Dict[str, float]:
        """Evaluate model performance"""
        performance = {}
        
        # Basic metrics
        performance['accuracy'] = accuracy_score(y_true, y_pred)
        
        # For classification models
        if hasattr(model, 'predict_proba'):
            y_proba = model.predict_proba(X_test)[:, 1]
            performance['auc'] = roc_auc_score(y_true, y_proba)
            performance['precision'] = precision_score(y_true, y_pred, average='weighted')
            performance['recall'] = recall_score(y_true, y_pred, average='weighted')
            performance['f1'] = f1_score(y_true, y_pred, average='weighted')
        
        return performance
    
    def _save_model(self, model: Any, model_name: str):
        """Save model to disk"""
        model_path = f'models/trained/{model_name}.pkl'
        
        try:
            joblib.dump(model, model_path)
        except Exception as e:
            self.logger.error(f"Failed to save model {model_name}: {e}")
            raise
    
    def _save_scaler(self, scaler: StandardScaler, model_name: str):
        """Save scaler to disk"""
        scaler_path = f'models/trained/{model_name}_scaler.pkl'
        
        try:
            joblib.dump(scaler, scaler_path)
        except Exception as e:
            self.logger.error(f"Failed to save scaler for {model_name}: {e}")
            raise
    
    def load_model(self, model_name: str) -> Any:
        """Load model from disk"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        model_path = self.models[model_name].model_path
        
        try:
            model = joblib.load(model_path)
            self.logger.info(f"Loaded model: {model_name}")
            return model
        except Exception as e:
            self.logger.error(f"Failed to load model {model_name}: {e}")
            raise
    
    def load_scaler(self, model_name: str) -> StandardScaler:
        """Load scaler from disk"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        scaler_path = self.models[model_name].metadata['scaler_path']
        
        try:
            scaler = joblib.load(scaler_path)
            return scaler
        except Exception as e:
            self.logger.error(f"Failed to load scaler for {model_name}: {e}")
            raise
    
    def predict(self, model_name: str, X: pd.DataFrame) -> np.ndarray:
        """Make predictions using a model"""
        model = self.load_model(model_name)
        scaler = self.load_scaler(model_name)
        
        # Scale features
        X_scaled = scaler.transform(X)
        
        # Make predictions
        predictions = model.predict(X_scaled)
        
        return predictions
    
    def predict_proba(self, model_name: str, X: pd.DataFrame) -> np.ndarray:
        """Make probability predictions using a model"""
        model = self.load_model(model_name)
        scaler = self.load_scaler(model_name)
        
        # Scale features
        X_scaled = scaler.transform(X)
        
        # Make probability predictions
        if hasattr(model, 'predict_proba'):
            probabilities = model.predict_proba(X_scaled)
            return probabilities
        else:
            raise ValueError(f"Model {model_name} does not support probability predictions")
    
    def retrain_model(self, model_name: str, X: pd.DataFrame, y: pd.Series, 
                     config: TrainingConfig = None) -> ModelInfo:
        """Retrain an existing model with new data"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        # Archive current model
        self.archive_model(model_name)
        
        # Retrain model
        return self.train_model(model_name, X, y, config)
    
    def archive_model(self, model_name: str):
        """Archive a model"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            archive_dir = Path(f'models/archived/{model_name}_{timestamp}')
            archive_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy model files
            model_path = self.models[model_name].model_path
            scaler_path = self.models[model_name].metadata['scaler_path']
            info_path = f'models/trained/{model_name}_info.json'
            
            import shutil
            shutil.copy2(model_path, archive_dir / f'{model_name}.pkl')
            shutil.copy2(scaler_path, archive_dir / f'{model_name}_scaler.pkl')
            shutil.copy2(info_path, archive_dir / f'{model_name}_info.json')
            
            self.logger.info(f"Archived model: {model_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to archive model {model_name}: {e}")
            raise
    
    def delete_model(self, model_name: str):
        """Delete a model"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        try:
            # Remove files
            model_path = self.models[model_name].model_path
            scaler_path = self.models[model_name].metadata['scaler_path']
            info_path = f'models/trained/{model_name}_info.json'
            
            if os.path.exists(model_path):
                os.remove(model_path)
            if os.path.exists(scaler_path):
                os.remove(scaler_path)
            if os.path.exists(info_path):
                os.remove(info_path)
            
            # Remove from memory
            del self.models[model_name]
            
            self.logger.info(f"Deleted model: {model_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to delete model {model_name}: {e}")
            raise
    
    def compare_models(self, model_names: List[str]) -> pd.DataFrame:
        """Compare performance of multiple models"""
        comparison_data = []
        
        for model_name in model_names:
            if model_name in self.models:
                model_info = self.models[model_name]
                row = {
                    'Model': model_name,
                    'Algorithm': model_info.algorithm,
                    'Type': model_info.type,
                    'Version': model_info.version,
                    'Last Trained': model_info.last_trained,
                    **model_info.performance
                }
                comparison_data.append(row)
        
        return pd.DataFrame(comparison_data)
    
    def get_model_performance_history(self, model_name: str) -> List[Dict[str, Any]]:
        """Get performance history of a model"""
        history = []
        
        # Check archived models
        archived_dir = Path('models/archived')
        if archived_dir.exists():
            for archive_folder in archived_dir.glob(f'{model_name}_*'):
                info_file = archive_folder / f'{model_name}_info.json'
                if info_file.exists():
                    try:
                        with open(info_file, 'r') as f:
                            data = json.load(f)
                        history.append(data)
                    except Exception as e:
                        self.logger.error(f"Failed to load archived model info: {e}")
        
        # Add current model
        if model_name in self.models:
            history.append(asdict(self.models[model_name]))
        
        # Sort by last_trained
        history.sort(key=lambda x: x['last_trained'], reverse=True)
        
        return history
    
    def get_best_model(self, metric: str = 'accuracy') -> Optional[str]:
        """Get the best performing model based on a metric"""
        if not self.models:
            return None
        
        best_model = None
        best_score = -1
        
        for model_name, model_info in self.models.items():
            if metric in model_info.performance:
                score = model_info.performance[metric]
                if score > best_score:
                    best_score = score
                    best_model = model_name
        
        return best_model
    
    def get_model_summary(self) -> Dict[str, Any]:
        """Get summary of all models"""
        summary = {
            'total_models': len(self.models),
            'model_types': {},
            'algorithms': {},
            'best_performers': {}
        }
        
        for model_name, model_info in self.models.items():
            # Count by type
            model_type = model_info.type
            summary['model_types'][model_type] = summary['model_types'].get(model_type, 0) + 1
            
            # Count by algorithm
            algorithm = model_info.algorithm
            summary['algorithms'][algorithm] = summary['algorithms'].get(algorithm, 0) + 1
        
        # Find best performers
        metrics = ['accuracy', 'auc', 'f1', 'precision', 'recall']
        for metric in metrics:
            best_model = self.get_best_model(metric)
            if best_model:
                summary['best_performers'][metric] = {
                    'model': best_model,
                    'score': self.models[best_model].performance.get(metric, 0)
                }
        
        return summary
    
    def export_model(self, model_name: str, export_path: str, format: str = 'pkl'):
        """Export model to different formats"""
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        model = self.load_model(model_name)
        scaler = self.load_scaler(model_name)
        
        try:
            if format == 'pkl':
                joblib.dump({'model': model, 'scaler': scaler}, export_path)
            elif format == 'json':
                # For simple models, export parameters as JSON
                if hasattr(model, 'get_params'):
                    params = model.get_params()
                    with open(export_path, 'w') as f:
                        json.dump(params, f, indent=2)
                else:
                    raise ValueError("Model does not support JSON export")
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            self.logger.info(f"Exported model {model_name} to {export_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to export model {model_name}: {e}")
            raise

# Global model manager instance
model_manager = None

def get_model_manager() -> ModelManager:
    """Get global model manager instance"""
    global model_manager
    if model_manager is None:
        model_manager = ModelManager()
    return model_manager

def init_model_manager(config: Dict[str, Any] = None) -> ModelManager:
    """Initialize model manager"""
    global model_manager
    model_manager = ModelManager(config)
    return model_manager

def main():
    """Main function for testing"""
    print("🤖 Medical AI System - Model Manager")
    print("=" * 50)
    
    # Initialize model manager
    manager = ModelManager()
    
    # Register some example models
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.svm import SVC
    
    manager.register_model('logistic_regression', LogisticRegression, 'classification', 'Logistic Regression')
    manager.register_model('random_forest', RandomForestClassifier, 'classification', 'Random Forest')
    manager.register_model('svm', SVC, 'classification', 'Support Vector Machine')
    
    # Show registered models
    print("\n📋 Registered Models:")
    for name, info in manager.model_registry.items():
        print(f"  {name}: {info['algorithm']} ({info['type']})")
    
    # Show existing models
    print("\n💾 Existing Models:")
    if manager.models:
        for name, info in manager.models.items():
            print(f"  {name}: {info.algorithm} (v{info.version})")
    else:
        print("  No trained models found")
    
    # Show model summary
    summary = manager.get_model_summary()
    print(f"\n📊 Model Summary:")
    print(f"  Total models: {summary['total_models']}")
    print(f"  Model types: {summary['model_types']}")
    print(f"  Algorithms: {summary['algorithms']}")
    
    print("\n✅ Model manager test completed")

if __name__ == '__main__':
    main()
