#!/usr/bin/env python3
"""
Self-Training AI System with Meta Learning and Continuous Learning
نظام الذكاء الاصطناعي ذاتي التدريب مع التعلم فوق التعلم والتعلم المستمر
"""

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import joblib
import pickle
import json
import logging
import asyncio
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Advanced ML Libraries
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
import optuna
from optuna.samplers import TPESampler
import mlflow
import mlflow.sklearn
import mlflow.pytorch

# Meta Learning
try:
    import learn2learn as l2l
    META_LEARNING_AVAILABLE = True
except ImportError:
    META_LEARNING_AVAILABLE = False
    logging.warning("Learn2Learn not available. Meta learning will be disabled.")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LearningType(Enum):
    """Types of learning"""
    CONTINUOUS = "continuous"
    META = "meta"
    FEDERATED = "federated"
    ACTIVE = "active"
    REINFORCEMENT = "reinforcement"

@dataclass
class ModelPerformance:
    """Model performance metrics"""
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    training_time: float
    inference_time: float
    data_size: int
    timestamp: datetime
    version: str

@dataclass
class TrainingTask:
    """Training task configuration"""
    task_id: str
    model_type: str
    data_source: str
    hyperparameters: Dict[str, Any]
    learning_type: LearningType
    priority: int
    schedule: Optional[str] = None
    dependencies: List[str] = None

class MetaLearner(nn.Module):
    """Meta-Learning model for rapid adaptation"""
    
    def __init__(self, input_size: int, hidden_size: int, output_size: int):
        super(MetaLearner, self).__init__()
        
        self.feature_extractor = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(0.3)
        )
        
        self.classifier = nn.Linear(hidden_size, output_size)
        
        # Meta-learning components
        self.meta_optimizer = optim.Adam(self.parameters(), lr=0.001)
        self.inner_optimizer = optim.SGD(self.parameters(), lr=0.01)
        
    def forward(self, x):
        features = self.feature_extractor(x)
        return self.classifier(features)
    
    def adapt(self, support_data, support_labels, adaptation_steps=5):
        """Adapt to new task using few-shot learning"""
        for _ in range(adaptation_steps):
            self.inner_optimizer.zero_grad()
            outputs = self(support_data)
            loss = nn.CrossEntropyLoss()(outputs, support_labels)
            loss.backward()
            self.inner_optimizer.step()
        
        return self

class ContinuousLearner:
    """Continuous learning system"""
    
    def __init__(self, model_name: str, model_type: str):
        self.model_name = model_name
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.performance_history = []
        self.training_queue = []
        self.is_training = False
        
        # Performance thresholds
        self.accuracy_threshold = 0.85
        self.degradation_threshold = 0.05
        
        # Initialize MLflow
        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        mlflow.set_experiment(f"continuous_learning_{model_name}")
        
        logger.info(f"Initialized continuous learner for {model_name}")
    
    def add_training_task(self, task: TrainingTask):
        """Add training task to queue"""
        self.training_queue.append(task)
        self.training_queue.sort(key=lambda x: x.priority, reverse=True)
        logger.info(f"Added training task {task.task_id} to queue")
    
    async def continuous_training_loop(self):
        """Continuous training loop"""
        while True:
            try:
                if self.training_queue and not self.is_training:
                    task = self.training_queue.pop(0)
                    await self.execute_training_task(task)
                
                # Check model performance
                await self.monitor_performance()
                
                # Sleep for a while
                await asyncio.sleep(300)  # 5 minutes
                
            except Exception as e:
                logger.error(f"Error in continuous training loop: {e}")
                await asyncio.sleep(60)
    
    async def execute_training_task(self, task: TrainingTask):
        """Execute a training task"""
        self.is_training = True
        start_time = time.time()
        
        try:
            logger.info(f"Starting training task {task.task_id}")
            
            # Load data
            data = await self.load_data(task.data_source)
            
            # Prepare data
            X, y = self.prepare_data(data)
            
            # Train model based on learning type
            if task.learning_type == LearningType.CONTINUOUS:
                await self.continuous_learning(X, y, task.hyperparameters)
            elif task.learning_type == LearningType.META and META_LEARNING_AVAILABLE:
                await self.meta_learning(X, y, task.hyperparameters)
            elif task.learning_type == LearningType.ACTIVE:
                await self.active_learning(X, y, task.hyperparameters)
            else:
                await self.standard_training(X, y, task.hyperparameters)
            
            # Evaluate performance
            performance = await self.evaluate_performance(X, y)
            performance.training_time = time.time() - start_time
            
            # Log performance
            self.performance_history.append(performance)
            
            # Save model
            await self.save_model()
            
            # Log to MLflow
            with mlflow.start_run():
                mlflow.log_metric("accuracy", performance.accuracy)
                mlflow.log_metric("precision", performance.precision)
                mlflow.log_metric("recall", performance.recall)
                mlflow.log_metric("f1_score", performance.f1_score)
                mlflow.log_metric("training_time", performance.training_time)
                mlflow.log_params(task.hyperparameters)
                
                if self.model_type == "sklearn":
                    mlflow.sklearn.log_model(self.model, "model")
                elif self.model_type == "pytorch":
                    mlflow.pytorch.log_model(self.model, "model")
            
            logger.info(f"Completed training task {task.task_id}")
            
        except Exception as e:
            logger.error(f"Error in training task {task.task_id}: {e}")
        finally:
            self.is_training = False
    
    async def continuous_learning(self, X: np.ndarray, y: np.ndarray, hyperparameters: Dict[str, Any]):
        """Continuous learning with incremental updates"""
        if self.model is None:
            # Initialize model
            self.model = self.create_model(hyperparameters)
            self.model.fit(X, y)
        else:
            # Incremental learning
            if hasattr(self.model, 'partial_fit'):
                self.model.partial_fit(X, y)
            else:
                # Retrain with combined data
                X_combined = np.vstack([self.model.X_ if hasattr(self.model, 'X_') else X, X])
                y_combined = np.concatenate([self.model.y_ if hasattr(self.model, 'y_') else y, y])
                self.model.fit(X_combined, y_combined)
    
    async def meta_learning(self, X: np.ndarray, y: np.ndarray, hyperparameters: Dict[str, Any]):
        """Meta-learning for rapid adaptation"""
        if not META_LEARNING_AVAILABLE:
            logger.warning("Meta-learning not available, falling back to standard training")
            await self.standard_training(X, y, hyperparameters)
            return
        
        # Convert to PyTorch tensors
        X_tensor = torch.FloatTensor(X)
        y_tensor = torch.LongTensor(y)
        
        # Create meta-learner
        if self.model is None:
            self.model = MetaLearner(
                input_size=X.shape[1],
                hidden_size=hyperparameters.get('hidden_size', 128),
                output_size=len(np.unique(y))
            )
        
        # Meta-learning training
        for epoch in range(hyperparameters.get('meta_epochs', 10)):
            # Sample tasks
            tasks = self.sample_tasks(X_tensor, y_tensor, n_tasks=5)
            
            meta_loss = 0
            for task in tasks:
                support_data, support_labels, query_data, query_labels = task
                
                # Adapt to task
                adapted_model = self.model.adapt(support_data, support_labels)
                
                # Evaluate on query set
                with torch.no_grad():
                    query_outputs = adapted_model(query_data)
                    task_loss = nn.CrossEntropyLoss()(query_outputs, query_labels)
                    meta_loss += task_loss
            
            # Meta-update
            self.model.meta_optimizer.zero_grad()
            meta_loss.backward()
            self.model.meta_optimizer.step()
    
    async def active_learning(self, X: np.ndarray, y: np.ndarray, hyperparameters: Dict[str, Any]):
        """Active learning for efficient data labeling"""
        if self.model is None:
            self.model = self.create_model(hyperparameters)
        
        # Initial training with small dataset
        initial_size = min(100, len(X) // 10)
        X_initial, X_pool, y_initial, y_pool = train_test_split(
            X, y, train_size=initial_size, stratify=y, random_state=42
        )
        
        self.model.fit(X_initial, y_initial)
        
        # Active learning loop
        n_iterations = hyperparameters.get('active_iterations', 10)
        samples_per_iteration = hyperparameters.get('samples_per_iteration', 20)
        
        for iteration in range(n_iterations):
            if len(X_pool) == 0:
                break
            
            # Get predictions for unlabeled data
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(X_pool)
                uncertainty = 1 - np.max(probabilities, axis=1)
            else:
                # Use distance-based uncertainty for non-probabilistic models
                predictions = self.model.predict(X_pool)
                uncertainty = np.ones(len(X_pool))
            
            # Select most uncertain samples
            uncertain_indices = np.argsort(uncertainty)[-samples_per_iteration:]
            
            # Add selected samples to training set
            X_selected = X_pool[uncertain_indices]
            y_selected = y_pool[uncertain_indices]
            
            X_initial = np.vstack([X_initial, X_selected])
            y_initial = np.concatenate([y_initial, y_selected])
            
            # Remove selected samples from pool
            X_pool = np.delete(X_pool, uncertain_indices, axis=0)
            y_pool = np.delete(y_pool, uncertain_indices, axis=0)
            
            # Retrain model
            self.model.fit(X_initial, y_initial)
    
    async def standard_training(self, X: np.ndarray, y: np.ndarray, hyperparameters: Dict[str, Any]):
        """Standard model training"""
        self.model = self.create_model(hyperparameters)
        self.model.fit(X, y)
    
    def create_model(self, hyperparameters: Dict[str, Any]):
        """Create model based on type and hyperparameters"""
        if self.model_type == "random_forest":
            return RandomForestClassifier(
                n_estimators=hyperparameters.get('n_estimators', 100),
                max_depth=hyperparameters.get('max_depth', None),
                random_state=42
            )
        elif self.model_type == "gradient_boosting":
            return GradientBoostingRegressor(
                n_estimators=hyperparameters.get('n_estimators', 100),
                learning_rate=hyperparameters.get('learning_rate', 0.1),
                max_depth=hyperparameters.get('max_depth', 3),
                random_state=42
            )
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def prepare_data(self, data: Union[pd.DataFrame, np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for training"""
        if isinstance(data, pd.DataFrame):
            # Handle categorical variables
            categorical_columns = data.select_dtypes(include=['object']).columns
            for col in categorical_columns:
                data[col] = self.label_encoder.fit_transform(data[col])
            
            X = data.drop('target', axis=1, errors='ignore').values
            y = data['target'].values if 'target' in data.columns else np.zeros(len(data))
        else:
            X = data
            y = np.zeros(len(data))
        
        # Scale features
        X = self.scaler.fit_transform(X)
        
        return X, y
    
    async def load_data(self, data_source: str) -> Union[pd.DataFrame, np.ndarray]:
        """Load data from source"""
        if data_source.endswith('.csv'):
            return pd.read_csv(data_source)
        elif data_source.endswith('.json'):
            return pd.read_json(data_source)
        elif data_source.endswith('.pkl'):
            return pd.read_pickle(data_source)
        else:
            raise ValueError(f"Unsupported data source: {data_source}")
    
    async def evaluate_performance(self, X: np.ndarray, y: np.ndarray) -> ModelPerformance:
        """Evaluate model performance"""
        start_time = time.time()
        predictions = self.model.predict(X)
        inference_time = time.time() - start_time
        
        # Calculate metrics
        accuracy = accuracy_score(y, predictions)
        precision = precision_score(y, predictions, average='weighted', zero_division=0)
        recall = recall_score(y, predictions, average='weighted', zero_division=0)
        f1 = f1_score(y, predictions, average='weighted', zero_division=0)
        
        return ModelPerformance(
            model_name=self.model_name,
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            training_time=0,  # Will be set by caller
            inference_time=inference_time,
            data_size=len(X),
            timestamp=datetime.now(),
            version=f"v{len(self.performance_history) + 1}"
        )
    
    async def monitor_performance(self):
        """Monitor model performance and trigger retraining if needed"""
        if len(self.performance_history) < 2:
            return
        
        current_performance = self.performance_history[-1]
        previous_performance = self.performance_history[-2]
        
        # Check for performance degradation
        accuracy_degradation = previous_performance.accuracy - current_performance.accuracy
        
        if accuracy_degradation > self.degradation_threshold:
            logger.warning(f"Performance degradation detected: {accuracy_degradation:.3f}")
            
            # Create retraining task
            retraining_task = TrainingTask(
                task_id=f"retraining_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                model_type=self.model_type,
                data_source="latest_data",
                hyperparameters={},
                learning_type=LearningType.CONTINUOUS,
                priority=10  # High priority
            )
            
            self.add_training_task(retraining_task)
    
    async def save_model(self):
        """Save model to disk"""
        model_path = f"models/{self.model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        Path("models").mkdir(exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'performance_history': self.performance_history,
            'model_type': self.model_type,
            'timestamp': datetime.now()
        }
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Saved model to {model_path}")
    
    def sample_tasks(self, X: torch.Tensor, y: torch.Tensor, n_tasks: int = 5) -> List[Tuple]:
        """Sample tasks for meta-learning"""
        tasks = []
        n_samples = len(X)
        
        for _ in range(n_tasks):
            # Randomly sample support and query sets
            indices = torch.randperm(n_samples)
            support_size = n_samples // 4
            
            support_indices = indices[:support_size]
            query_indices = indices[support_size:support_size * 2]
            
            support_data = X[support_indices]
            support_labels = y[support_indices]
            query_data = X[query_indices]
            query_labels = y[query_indices]
            
            tasks.append((support_data, support_labels, query_data, query_labels))
        
        return tasks

class SelfTrainingAISystem:
    """Self-Training AI System Manager"""
    
    def __init__(self):
        self.learners = {}
        self.training_scheduler = None
        self.performance_monitor = None
        self.data_pipeline = None
        
        # Initialize components
        self._init_components()
        
        logger.info("Self-Training AI System initialized")
    
    def _init_components(self):
        """Initialize system components"""
        # Create learners for different model types
        self.learners['diabetes_prediction'] = ContinuousLearner(
            'diabetes_prediction', 'random_forest'
        )
        self.learners['heart_disease'] = ContinuousLearner(
            'heart_disease', 'gradient_boosting'
        )
        self.learners['cancer_detection'] = ContinuousLearner(
            'cancer_detection', 'random_forest'
        )
        
        # Initialize MLflow
        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        mlflow.set_experiment("self_training_ai_system")
    
    async def start_continuous_learning(self):
        """Start continuous learning for all models"""
        tasks = []
        
        for learner_name, learner in self.learners.items():
            task = asyncio.create_task(learner.continuous_training_loop())
            tasks.append(task)
        
        await asyncio.gather(*tasks)
    
    def add_training_task(self, model_name: str, task: TrainingTask):
        """Add training task for specific model"""
        if model_name in self.learners:
            self.learners[model_name].add_training_task(task)
        else:
            logger.error(f"Unknown model: {model_name}")
    
    def get_model_performance(self, model_name: str) -> List[ModelPerformance]:
        """Get performance history for model"""
        if model_name in self.learners:
            return self.learners[model_name].performance_history
        return []
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get system status"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'models': {},
            'total_training_tasks': 0,
            'active_training': 0
        }
        
        for model_name, learner in self.learners.items():
            status['models'][model_name] = {
                'is_training': learner.is_training,
                'queue_size': len(learner.training_queue),
                'performance_history_size': len(learner.performance_history),
                'latest_accuracy': learner.performance_history[-1].accuracy if learner.performance_history else 0
            }
            status['total_training_tasks'] += len(learner.training_queue)
            if learner.is_training:
                status['active_training'] += 1
        
        return status
    
    async def run_hyperparameter_optimization(self, model_name: str, data_source: str):
        """Run hyperparameter optimization for model"""
        def objective(trial):
            # Define hyperparameter search space
            if self.learners[model_name].model_type == "random_forest":
                params = {
                    'n_estimators': trial.suggest_int('n_estimators', 50, 300),
                    'max_depth': trial.suggest_int('max_depth', 3, 20),
                    'min_samples_split': trial.suggest_int('min_samples_split', 2, 20),
                    'min_samples_leaf': trial.suggest_int('min_samples_leaf', 1, 10)
                }
            else:
                params = {
                    'n_estimators': trial.suggest_int('n_estimators', 50, 300),
                    'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3),
                    'max_depth': trial.suggest_int('max_depth', 3, 10),
                    'subsample': trial.suggest_float('subsample', 0.6, 1.0)
                }
            
            # Load and prepare data
            data = asyncio.run(self.learners[model_name].load_data(data_source))
            X, y = self.learners[model_name].prepare_data(data)
            
            # Split data
            X_train, X_val, y_train, y_val = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Train model
            model = self.learners[model_name].create_model(params)
            model.fit(X_train, y_train)
            
            # Evaluate
            predictions = model.predict(X_val)
            accuracy = accuracy_score(y_val, predictions)
            
            return accuracy
        
        # Create study
        study = optuna.create_study(direction='maximize', sampler=TPESampler())
        study.optimize(objective, n_trials=50)
        
        # Get best parameters
        best_params = study.best_params
        best_accuracy = study.best_value
        
        logger.info(f"Best parameters for {model_name}: {best_params}")
        logger.info(f"Best accuracy: {best_accuracy:.4f}")
        
        # Create training task with best parameters
        task = TrainingTask(
            task_id=f"optimized_{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            model_type=self.learners[model_name].model_type,
            data_source=data_source,
            hyperparameters=best_params,
            learning_type=LearningType.CONTINUOUS,
            priority=15  # Very high priority
        )
        
        self.add_training_task(model_name, task)
        
        return best_params, best_accuracy

def get_self_training_system() -> SelfTrainingAISystem:
    """Get self-training AI system instance"""
    return SelfTrainingAISystem()

def init_self_training_system() -> SelfTrainingAISystem:
    """Initialize self-training AI system"""
    return SelfTrainingAISystem()

# Example usage
if __name__ == "__main__":
    async def main():
        # Initialize system
        system = init_self_training_system()
        
        # Add training tasks
        task1 = TrainingTask(
            task_id="diabetes_retraining_001",
            model_type="random_forest",
            data_source="data/diabetes_latest.csv",
            hyperparameters={'n_estimators': 150, 'max_depth': 10},
            learning_type=LearningType.CONTINUOUS,
            priority=5
        )
        
        system.add_training_task("diabetes_prediction", task1)
        
        # Start continuous learning
        await system.start_continuous_learning()
    
    # Run the system
    asyncio.run(main()) 