#!/usr/bin/env python3
"""
Auto Training Pipeline for Medical AI Models
نظام التدريب الآلي للنماذج الطبية
"""

import os
import sys
import json
import logging
import asyncio
import threading
import time
import schedule
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import joblib
import pickle

# Advanced ML
import optuna
from optuna.samplers import TPESampler
import mlflow
import mlflow.sklearn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AutoTrainingPipeline:
    """Automated training pipeline for medical AI models"""
    
    def __init__(self, config_path: str = "config/auto_training_config.json"):
        self.config = self._load_config(config_path)
        self.models = {}
        self.training_history = []
        self.is_training = False
        
        # Initialize MLflow
        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        mlflow.set_experiment("auto_training_pipeline")
        
        # Create directories
        self._create_directories()
        
        logger.info("Auto Training Pipeline initialized")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load training configuration"""
        default_config = {
            'training_schedule': {
                'daily_retrain': True,
                'retrain_time': '02:00',  # 2 AM
                'performance_threshold': 0.85,
                'max_training_time': 3600  # 1 hour
            },
            'models': {
                'diabetes_prediction': {
                    'type': 'classification',
                    'algorithm': 'random_forest',
                    'hyperparameters': {
                        'n_estimators': [50, 100, 200],
                        'max_depth': [3, 5, 10, None],
                        'min_samples_split': [2, 5, 10]
                    },
                    'data_source': 'datasets/diabetes_data.csv',
                    'target_column': 'diabetes',
                    'features': ['age', 'glucose', 'bmi', 'blood_pressure', 'smoking', 'family_history']
                },
                'heart_disease': {
                    'type': 'classification',
                    'algorithm': 'gradient_boosting',
                    'hyperparameters': {
                        'n_estimators': [50, 100, 200],
                        'learning_rate': [0.01, 0.1, 0.2],
                        'max_depth': [3, 5, 7]
                    },
                    'data_source': 'datasets/heart_disease_data.csv',
                    'target_column': 'heart_disease',
                    'features': ['age', 'sex', 'chest_pain', 'blood_pressure', 'cholesterol', 'glucose', 'ecg', 'max_hr', 'exercise_angina', 'st_depression']
                },
                'cancer_detection': {
                    'type': 'classification',
                    'algorithm': 'logistic_regression',
                    'hyperparameters': {
                        'C': [0.1, 1.0, 10.0],
                        'penalty': ['l1', 'l2'],
                        'solver': ['liblinear', 'saga']
                    },
                    'data_source': 'datasets/cancer_data.csv',
                    'target_column': 'cancer',
                    'features': ['radius', 'texture', 'perimeter', 'area', 'smoothness', 'compactness', 'concavity', 'concave_points', 'symmetry', 'fractal_dimension']
                }
            },
            'data_preprocessing': {
                'handle_missing_values': True,
                'feature_scaling': True,
                'feature_selection': True,
                'cross_validation_folds': 5
            },
            'model_evaluation': {
                'metrics': ['accuracy', 'precision', 'recall', 'f1_score', 'auc'],
                'test_size': 0.2,
                'random_state': 42
            }
        }
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    file_config = json.load(f)
                    default_config.update(file_config)
                logger.info(f"Loaded configuration from {config_path}")
            except Exception as e:
                logger.warning(f"Could not load config file: {e}")
        
        return default_config
    
    def _create_directories(self):
        """Create necessary directories"""
        directories = [
            'models_training',
            'training_logs',
            'datasets',
            'config',
            'models'
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
    
    def load_training_data(self, model_name: str) -> Tuple[np.ndarray, np.ndarray]:
        """Load training data for a specific model"""
        model_config = self.config['models'].get(model_name)
        if not model_config:
            raise ValueError(f"Model {model_name} not found in configuration")
        
        data_path = model_config['data_source']
        if not os.path.exists(data_path):
            # Generate synthetic data if real data doesn't exist
            logger.warning(f"Data file {data_path} not found. Generating synthetic data.")
            return self._generate_synthetic_data(model_name, model_config)
        
        try:
            # Load real data
            data = pd.read_csv(data_path)
            
            # Extract features and target
            features = data[model_config['features']].values
            target = data[model_config['target_column']].values
            
            # Handle missing values
            if self.config['data_preprocessing']['handle_missing_values']:
                features = np.nan_to_num(features, nan=0)
            
            # Feature scaling
            if self.config['data_preprocessing']['feature_scaling']:
                scaler = StandardScaler()
                features = scaler.fit_transform(features)
                
                # Save scaler
                scaler_path = f"models/{model_name}_scaler.pkl"
                joblib.dump(scaler, scaler_path)
            
            logger.info(f"Loaded training data for {model_name}: {features.shape}")
            return features, target
            
        except Exception as e:
            logger.error(f"Error loading data for {model_name}: {e}")
            return self._generate_synthetic_data(model_name, model_config)
    
    def _generate_synthetic_data(self, model_name: str, model_config: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic training data"""
        n_samples = 1000
        n_features = len(model_config['features'])
        
        # Generate synthetic features
        np.random.seed(42)
        features = np.random.randn(n_samples, n_features)
        
        # Generate synthetic target based on model type
        if model_config['type'] == 'classification':
            # Create synthetic classification target
            if model_name == 'diabetes_prediction':
                # Diabetes prediction based on glucose, age, bmi
                glucose = features[:, 1]  # glucose column
                age = features[:, 0]      # age column
                bmi = features[:, 2]      # bmi column
                
                # Simple rule-based target generation
                target = ((glucose > 140) | (age > 50) | (bmi > 30)).astype(int)
            
            elif model_name == 'heart_disease':
                # Heart disease prediction
                age = features[:, 0]
                blood_pressure = features[:, 3]
                cholesterol = features[:, 4]
                
                target = ((age > 60) | (blood_pressure > 140) | (cholesterol > 200)).astype(int)
            
            elif model_name == 'cancer_detection':
                # Cancer detection
                radius = features[:, 0]
                texture = features[:, 1]
                perimeter = features[:, 2]
                
                target = ((radius > 1.5) | (texture > 1.2) | (perimeter > 2.0)).astype(int)
            
            else:
                target = np.random.randint(0, 2, n_samples)
        
        else:
            # Regression target
            target = np.random.randn(n_samples)
        
        logger.info(f"Generated synthetic data for {model_name}: {features.shape}")
        return features, target
    
    def create_model(self, model_name: str, hyperparameters: Dict[str, Any]):
        """Create model based on configuration"""
        model_config = self.config['models'].get(model_name)
        if not model_config:
            raise ValueError(f"Model {model_name} not found in configuration")
        
        algorithm = model_config['algorithm']
        
        if algorithm == 'random_forest':
            return RandomForestClassifier(
                n_estimators=hyperparameters.get('n_estimators', 100),
                max_depth=hyperparameters.get('max_depth', None),
                min_samples_split=hyperparameters.get('min_samples_split', 2),
                random_state=42
            )
        
        elif algorithm == 'gradient_boosting':
            return GradientBoostingRegressor(
                n_estimators=hyperparameters.get('n_estimators', 100),
                learning_rate=hyperparameters.get('learning_rate', 0.1),
                max_depth=hyperparameters.get('max_depth', 3),
                random_state=42
            )
        
        elif algorithm == 'logistic_regression':
            return LogisticRegression(
                C=hyperparameters.get('C', 1.0),
                penalty=hyperparameters.get('penalty', 'l2'),
                solver=hyperparameters.get('solver', 'liblinear'),
                random_state=42
            )
        
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")
    
    def objective_function(self, trial, model_name: str, X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray, y_val: np.ndarray):
        """Objective function for hyperparameter optimization"""
        model_config = self.config['models'].get(model_name)
        if not model_config:
            return 0.0
        
        # Suggest hyperparameters
        hyperparameters = {}
        for param_name, param_values in model_config['hyperparameters'].items():
            if isinstance(param_values[0], int):
                hyperparameters[param_name] = trial.suggest_int(param_name, min(param_values), max(param_values))
            elif isinstance(param_values[0], float):
                hyperparameters[param_name] = trial.suggest_float(param_name, min(param_values), max(param_values))
            else:
                hyperparameters[param_name] = trial.suggest_categorical(param_name, param_values)
        
        # Create and train model
        model = self.create_model(model_name, hyperparameters)
        model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = model.predict(X_val)
        
        # Calculate score based on model type
        if model_config['type'] == 'classification':
            score = accuracy_score(y_val, y_pred)
        else:
            score = model.score(X_val, y_val)
        
        return score
    
    def train_model(self, model_name: str) -> Dict[str, Any]:
        """Train a specific model with hyperparameter optimization"""
        logger.info(f"Starting training for model: {model_name}")
        
        try:
            # Load data
            X, y = self.load_training_data(model_name)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, 
                test_size=self.config['model_evaluation']['test_size'],
                random_state=self.config['model_evaluation']['random_state']
            )
            
            # Hyperparameter optimization
            study = optuna.create_study(direction='maximize', sampler=TPESampler())
            study.optimize(
                lambda trial: self.objective_function(trial, model_name, X_train, y_train, X_test, y_test),
                n_trials=20
            )
            
            # Get best hyperparameters
            best_params = study.best_params
            best_score = study.best_value
            
            # Train final model with best parameters
            final_model = self.create_model(model_name, best_params)
            final_model.fit(X_train, y_train)
            
            # Evaluate final model
            y_pred = final_model.predict(X_test)
            
            # Calculate metrics
            metrics = self._calculate_metrics(y_test, y_pred, model_name)
            
            # Save model
            model_path = f"models/{model_name}_model.pkl"
            joblib.dump(final_model, model_path)
            
            # Log to MLflow
            with mlflow.start_run():
                mlflow.log_params(best_params)
                for metric_name, metric_value in metrics.items():
                    mlflow.log_metric(metric_name, metric_value)
                mlflow.sklearn.log_model(final_model, f"{model_name}_model")
            
            # Save training history
            training_record = {
                'model_name': model_name,
                'timestamp': datetime.now().isoformat(),
                'best_hyperparameters': best_params,
                'best_score': best_score,
                'metrics': metrics,
                'model_path': model_path
            }
            
            self.training_history.append(training_record)
            
            # Save training log
            self._save_training_log(training_record)
            
            logger.info(f"Training completed for {model_name}. Best score: {best_score:.4f}")
            
            return training_record
            
        except Exception as e:
            logger.error(f"Error training model {model_name}: {e}")
            return {'error': str(e)}
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray, model_name: str) -> Dict[str, float]:
        """Calculate evaluation metrics"""
        model_config = self.config['models'].get(model_name)
        
        metrics = {}
        
        if model_config['type'] == 'classification':
            metrics['accuracy'] = accuracy_score(y_true, y_pred)
            metrics['precision'] = precision_score(y_true, y_pred, average='weighted', zero_division=0)
            metrics['recall'] = recall_score(y_true, y_pred, average='weighted', zero_division=0)
            metrics['f1_score'] = f1_score(y_true, y_pred, average='weighted', zero_division=0)
            
            # Calculate AUC if binary classification
            if len(np.unique(y_true)) == 2:
                try:
                    metrics['auc'] = roc_auc_score(y_true, y_pred)
                except:
                    metrics['auc'] = 0.0
        else:
            # Regression metrics
            from sklearn.metrics import mean_squared_error, r2_score
            metrics['mse'] = mean_squared_error(y_true, y_pred)
            metrics['r2_score'] = r2_score(y_true, y_pred)
        
        return metrics
    
    def _save_training_log(self, training_record: Dict[str, Any]):
        """Save training log to file"""
        log_path = f"training_logs/{training_record['model_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(log_path, 'w') as f:
            json.dump(training_record, f, indent=2, default=str)
    
    def train_all_models(self) -> Dict[str, Any]:
        """Train all configured models"""
        logger.info("Starting training for all models")
        
        results = {}
        
        for model_name in self.config['models'].keys():
            try:
                result = self.train_model(model_name)
                results[model_name] = result
            except Exception as e:
                logger.error(f"Error training {model_name}: {e}")
                results[model_name] = {'error': str(e)}
        
        # Save overall training summary
        self._save_training_summary(results)
        
        return results
    
    def _save_training_summary(self, results: Dict[str, Any]):
        """Save training summary"""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_models': len(results),
            'successful_training': len([r for r in results.values() if 'error' not in r]),
            'failed_training': len([r for r in results.values() if 'error' in r]),
            'results': results
        }
        
        summary_path = f"training_logs/training_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
    
    def schedule_training(self):
        """Schedule automatic training"""
        schedule_time = self.config['training_schedule']['retrain_time']
        
        if self.config['training_schedule']['daily_retrain']:
            schedule.every().day.at(schedule_time).do(self.train_all_models)
            logger.info(f"Scheduled daily training at {schedule_time}")
        
        # Run scheduled tasks
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def start_auto_training(self):
        """Start automatic training in background"""
        if not self.is_training:
            self.is_training = True
            training_thread = threading.Thread(target=self.schedule_training, daemon=True)
            training_thread.start()
            logger.info("Auto training started in background")
    
    def stop_auto_training(self):
        """Stop automatic training"""
        self.is_training = False
        logger.info("Auto training stopped")
    
    def get_training_status(self) -> Dict[str, Any]:
        """Get current training status"""
        return {
            'is_training': self.is_training,
            'total_models': len(self.config['models']),
            'training_history_count': len(self.training_history),
            'last_training': self.training_history[-1] if self.training_history else None,
            'scheduled_time': self.config['training_schedule']['retrain_time']
        }

def get_auto_training_pipeline() -> AutoTrainingPipeline:
    """Get auto training pipeline instance"""
    return AutoTrainingPipeline()

def init_auto_training_pipeline() -> AutoTrainingPipeline:
    """Initialize auto training pipeline"""
    return AutoTrainingPipeline()

# Example usage
if __name__ == "__main__":
    # Initialize pipeline
    pipeline = init_auto_training_pipeline()
    
    # Train all models
    results = pipeline.train_all_models()
    print("Training results:", json.dumps(results, indent=2))
    
    # Start auto training
    pipeline.start_auto_training()
    
    # Keep running
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        pipeline.stop_auto_training()
        print("Auto training stopped") 