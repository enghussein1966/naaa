#!/usr/bin/env python3
"""
Model Monitoring and Drift Detection System
نظام مراقبة جودة النماذج وكشف الانحراف
"""

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.decomposition import PCA
import scipy.stats as stats
from scipy.spatial.distance import jensenshannon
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

# Advanced monitoring libraries
import mlflow
import mlflow.sklearn
import mlflow.pytorch
from evidently import ColumnMapping
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, TargetDriftPreset
from evidently.metrics import DataDriftTable, TargetDriftTable

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DriftType(Enum):
    """Types of data drift"""
    COVARIATE = "covariate"
    LABEL = "label"
    CONCEPT = "concept"
    FEATURE = "feature"

@dataclass
class DriftAlert:
    """Drift alert structure"""
    alert_id: str
    drift_type: DriftType
    severity: str
    feature_name: Optional[str]
    drift_score: float
    threshold: float
    timestamp: datetime
    description: str
    recommendations: List[str]

@dataclass
class ModelPerformance:
    """Model performance metrics"""
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc_score: float
    inference_time: float
    data_size: int
    timestamp: datetime
    version: str

class StatisticalDriftDetector:
    """Statistical drift detection methods"""
    
    @staticmethod
    def kolmogorov_smirnov_test(reference_data: np.ndarray, current_data: np.ndarray) -> Tuple[float, float]:
        """Kolmogorov-Smirnov test for distribution drift"""
        statistic, p_value = stats.ks_2samp(reference_data, current_data)
        return statistic, p_value
    
    @staticmethod
    def jensen_shannon_divergence(reference_data: np.ndarray, current_data: np.ndarray) -> float:
        """Jensen-Shannon divergence for distribution similarity"""
        # Create histograms
        hist_ref, _ = np.histogram(reference_data, bins=50, density=True)
        hist_curr, _ = np.histogram(current_data, bins=50, density=True)
        
        # Normalize
        hist_ref = hist_ref / np.sum(hist_ref)
        hist_curr = hist_curr / np.sum(hist_curr)
        
        # Calculate JS divergence
        js_divergence = jensenshannon(hist_ref, hist_curr)
        return js_divergence
    
    @staticmethod
    def population_stability_index(reference_data: np.ndarray, current_data: np.ndarray) -> float:
        """Population Stability Index (PSI) for drift detection"""
        # Create bins
        bins = np.linspace(min(reference_data.min(), current_data.min()),
                          max(reference_data.max(), current_data.max()), 11)
        
        # Calculate histograms
        hist_ref, _ = np.histogram(reference_data, bins=bins)
        hist_curr, _ = np.histogram(current_data, bins=bins)
        
        # Normalize
        hist_ref = hist_ref / np.sum(hist_ref)
        hist_curr = hist_curr / np.sum(hist_curr)
        
        # Calculate PSI
        psi = 0
        for i in range(len(hist_ref)):
            if hist_ref[i] > 0 and hist_curr[i] > 0:
                psi += (hist_curr[i] - hist_ref[i]) * np.log(hist_curr[i] / hist_ref[i])
        
        return psi

class ConceptDriftDetector:
    """Concept drift detection methods"""
    
    def __init__(self, window_size: int = 1000):
        self.window_size = window_size
        self.performance_history = []
        self.drift_threshold = 0.05
    
    def detect_concept_drift(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        """Detect concept drift using performance degradation"""
        # Calculate current performance
        current_accuracy = accuracy_score(y_true, y_pred)
        
        # Add to history
        self.performance_history.append({
            'accuracy': current_accuracy,
            'timestamp': datetime.now()
        })
        
        # Keep only recent history
        if len(self.performance_history) > self.window_size:
            self.performance_history = self.performance_history[-self.window_size:]
        
        # Detect drift
        drift_detected = False
        drift_score = 0.0
        
        if len(self.performance_history) >= 10:
            # Calculate moving average
            recent_accuracies = [p['accuracy'] for p in self.performance_history[-10:]]
            historical_accuracies = [p['accuracy'] for p in self.performance_history[:-10]]
            
            if historical_accuracies:
                recent_avg = np.mean(recent_accuracies)
                historical_avg = np.mean(historical_accuracies)
                
                drift_score = historical_avg - recent_avg
                drift_detected = drift_score > self.drift_threshold
        
        return {
            'drift_detected': drift_detected,
            'drift_score': drift_score,
            'current_accuracy': current_accuracy,
            'threshold': self.drift_threshold
        }

class ModelMonitoringSystem:
    """Comprehensive model monitoring system"""
    
    def __init__(self, model_name: str, model_type: str):
        self.model_name = model_name
        self.model_type = model_type
        self.model = None
        self.reference_data = None
        self.reference_predictions = None
        self.drift_detector = StatisticalDriftDetector()
        self.concept_drift_detector = ConceptDriftDetector()
        self.alerts = []
        self.performance_history = []
        
        # Drift thresholds
        self.ks_threshold = 0.05
        self.js_threshold = 0.1
        self.psi_threshold = 0.25
        
        # Performance thresholds
        self.accuracy_threshold = 0.85
        self.degradation_threshold = 0.05
        
        # Initialize MLflow
        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        mlflow.set_experiment(f"model_monitoring_{model_name}")
        
        logger.info(f"Initialized model monitoring for {model_name}")
    
    def set_reference_data(self, reference_data: np.ndarray, reference_predictions: np.ndarray):
        """Set reference data for drift detection"""
        self.reference_data = reference_data
        self.reference_predictions = reference_predictions
        logger.info(f"Set reference data for {self.model_name}")
    
    def load_model(self, model_path: str):
        """Load model from path"""
        try:
            if self.model_type == "sklearn":
                self.model = joblib.load(model_path)
            elif self.model_type == "pytorch":
                self.model = torch.load(model_path, map_location=torch.device('cpu'))
            else:
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
            
            logger.info(f"Loaded model from {model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
    
    async def monitor_batch(self, current_data: np.ndarray, current_labels: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """Monitor a batch of new data"""
        monitoring_results = {
            'timestamp': datetime.now().isoformat(),
            'model_name': self.model_name,
            'data_size': len(current_data),
            'drift_detected': False,
            'alerts': [],
            'performance_metrics': None
        }
        
        # Data drift detection
        if self.reference_data is not None:
            drift_results = await self.detect_data_drift(current_data)
            monitoring_results.update(drift_results)
        
        # Performance monitoring
        if current_labels is not None and self.model is not None:
            performance_results = await self.monitor_performance(current_data, current_labels)
            monitoring_results['performance_metrics'] = performance_results
        
        # Concept drift detection
        if current_labels is not None and self.model is not None:
            predictions = self.predict(current_data)
            concept_drift_results = self.concept_drift_detector.detect_concept_drift(current_labels, predictions)
            monitoring_results.update(concept_drift_results)
        
        # Generate alerts
        alerts = self.generate_alerts(monitoring_results)
        monitoring_results['alerts'] = alerts
        self.alerts.extend(alerts)
        
        # Log to MLflow
        await self.log_monitoring_results(monitoring_results)
        
        return monitoring_results
    
    async def detect_data_drift(self, current_data: np.ndarray) -> Dict[str, Any]:
        """Detect data drift using multiple methods"""
        drift_results = {
            'drift_detected': False,
            'drift_scores': {},
            'feature_drift': {}
        }
        
        # Detect drift for each feature
        for i in range(current_data.shape[1]):
            feature_name = f"feature_{i}"
            
            # KS test
            ks_stat, ks_pvalue = self.drift_detector.kolmogorov_smirnov_test(
                self.reference_data[:, i], current_data[:, i]
            )
            
            # JS divergence
            js_divergence = self.drift_detector.jensen_shannon_divergence(
                self.reference_data[:, i], current_data[:, i]
            )
            
            # PSI
            psi = self.drift_detector.population_stability_index(
                self.reference_data[:, i], current_data[:, i]
            )
            
            # Determine if drift is detected
            drift_detected = (
                ks_pvalue < self.ks_threshold or
                js_divergence > self.js_threshold or
                psi > self.psi_threshold
            )
            
            drift_results['feature_drift'][feature_name] = {
                'drift_detected': drift_detected,
                'ks_statistic': ks_stat,
                'ks_pvalue': ks_pvalue,
                'js_divergence': js_divergence,
                'psi': psi
            }
            
            if drift_detected:
                drift_results['drift_detected'] = True
        
        # Overall drift scores
        drift_results['drift_scores'] = {
            'ks_pvalues': [drift_results['feature_drift'][f]['ks_pvalue'] for f in drift_results['feature_drift']],
            'js_divergences': [drift_results['feature_drift'][f]['js_divergence'] for f in drift_results['feature_drift']],
            'psi_scores': [drift_results['feature_drift'][f]['psi'] for f in drift_results['feature_drift']]
        }
        
        return drift_results
    
    async def monitor_performance(self, current_data: np.ndarray, current_labels: np.ndarray) -> ModelPerformance:
        """Monitor model performance"""
        start_time = time.time()
        predictions = self.predict(current_data)
        inference_time = time.time() - start_time
        
        # Calculate metrics
        accuracy = accuracy_score(current_labels, predictions)
        precision = precision_score(current_labels, predictions, average='weighted', zero_division=0)
        recall = recall_score(current_labels, predictions, average='weighted', zero_division=0)
        f1 = f1_score(current_labels, predictions, average='weighted', zero_division=0)
        
        # Calculate AUC if binary classification
        auc_score = 0.0
        if len(np.unique(current_labels)) == 2:
            try:
                auc_score = roc_auc_score(current_labels, predictions)
            except:
                pass
        
        performance = ModelPerformance(
            model_name=self.model_name,
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            auc_score=auc_score,
            inference_time=inference_time,
            data_size=len(current_data),
            timestamp=datetime.now(),
            version=f"v{len(self.performance_history) + 1}"
        )
        
        self.performance_history.append(performance)
        
        return performance
    
    def predict(self, data: np.ndarray) -> np.ndarray:
        """Make predictions using the model"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        try:
            if self.model_type == "sklearn":
                return self.model.predict(data)
            elif self.model_type == "pytorch":
                self.model.eval()
                with torch.no_grad():
                    data_tensor = torch.FloatTensor(data)
                    outputs = self.model(data_tensor)
                    return torch.argmax(outputs, dim=1).numpy()
            else:
                return self.model.predict(data)
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            return np.zeros(len(data))
    
    def generate_alerts(self, monitoring_results: Dict[str, Any]) -> List[DriftAlert]:
        """Generate alerts based on monitoring results"""
        alerts = []
        
        # Data drift alerts
        if monitoring_results.get('drift_detected', False):
            for feature_name, drift_info in monitoring_results.get('feature_drift', {}).items():
                if drift_info['drift_detected']:
                    severity = "HIGH" if drift_info['psi'] > 0.5 else "MEDIUM"
                    
                    alert = DriftAlert(
                        alert_id=f"drift_{feature_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        drift_type=DriftType.COVARIATE,
                        severity=severity,
                        feature_name=feature_name,
                        drift_score=drift_info['psi'],
                        threshold=self.psi_threshold,
                        timestamp=datetime.now(),
                        description=f"Data drift detected in feature {feature_name}",
                        recommendations=[
                            "Investigate the source of data drift",
                            "Consider retraining the model",
                            "Update feature engineering pipeline"
                        ]
                    )
                    alerts.append(alert)
        
        # Performance degradation alerts
        performance_metrics = monitoring_results.get('performance_metrics')
        if performance_metrics:
            if performance_metrics.accuracy < self.accuracy_threshold:
                alert = DriftAlert(
                    alert_id=f"performance_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    drift_type=DriftType.CONCEPT,
                    severity="HIGH",
                    feature_name=None,
                    drift_score=1 - performance_metrics.accuracy,
                    threshold=1 - self.accuracy_threshold,
                    timestamp=datetime.now(),
                    description=f"Model accuracy below threshold: {performance_metrics.accuracy:.3f}",
                    recommendations=[
                        "Retrain the model with new data",
                        "Investigate data quality issues",
                        "Consider model architecture changes"
                    ]
                )
                alerts.append(alert)
        
        # Concept drift alerts
        if monitoring_results.get('drift_detected', False):
            alert = DriftAlert(
                alert_id=f"concept_drift_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                drift_type=DriftType.CONCEPT,
                severity="HIGH",
                feature_name=None,
                drift_score=monitoring_results.get('drift_score', 0),
                threshold=self.concept_drift_detector.drift_threshold,
                timestamp=datetime.now(),
                description="Concept drift detected in model performance",
                recommendations=[
                    "Retrain the model immediately",
                    "Investigate changes in data distribution",
                    "Update model monitoring thresholds"
                ]
            )
            alerts.append(alert)
        
        return alerts
    
    async def log_monitoring_results(self, results: Dict[str, Any]):
        """Log monitoring results to MLflow"""
        try:
            with mlflow.start_run():
                # Log drift metrics
                if 'drift_scores' in results:
                    mlflow.log_metric("avg_ks_pvalue", np.mean(results['drift_scores']['ks_pvalues']))
                    mlflow.log_metric("avg_js_divergence", np.mean(results['drift_scores']['js_divergences']))
                    mlflow.log_metric("avg_psi", np.mean(results['drift_scores']['psi_scores']))
                
                # Log performance metrics
                if results.get('performance_metrics'):
                    perf = results['performance_metrics']
                    mlflow.log_metric("accuracy", perf.accuracy)
                    mlflow.log_metric("precision", perf.precision)
                    mlflow.log_metric("recall", perf.recall)
                    mlflow.log_metric("f1_score", perf.f1_score)
                    mlflow.log_metric("auc_score", perf.auc_score)
                    mlflow.log_metric("inference_time", perf.inference_time)
                
                # Log alerts
                mlflow.log_metric("alert_count", len(results.get('alerts', [])))
                
                # Log drift detection status
                mlflow.log_metric("drift_detected", int(results.get('drift_detected', False)))
                
        except Exception as e:
            logger.error(f"Error logging to MLflow: {e}")
    
    def get_monitoring_summary(self) -> Dict[str, Any]:
        """Get monitoring summary"""
        summary = {
            'model_name': self.model_name,
            'total_alerts': len(self.alerts),
            'performance_history_size': len(self.performance_history),
            'latest_performance': None,
            'drift_detection_rate': 0.0,
            'average_accuracy': 0.0
        }
        
        if self.performance_history:
            summary['latest_performance'] = {
                'accuracy': self.performance_history[-1].accuracy,
                'timestamp': self.performance_history[-1].timestamp.isoformat()
            }
            summary['average_accuracy'] = np.mean([p.accuracy for p in self.performance_history])
        
        if self.alerts:
            drift_alerts = [a for a in self.alerts if a.drift_type in [DriftType.COVARIATE, DriftType.CONCEPT]]
            summary['drift_detection_rate'] = len(drift_alerts) / len(self.alerts)
        
        return summary
    
    def export_monitoring_report(self, output_path: str):
        """Export comprehensive monitoring report"""
        report = {
            'model_name': self.model_name,
            'monitoring_period': {
                'start': self.performance_history[0].timestamp.isoformat() if self.performance_history else None,
                'end': self.performance_history[-1].timestamp.isoformat() if self.performance_history else None
            },
            'performance_summary': {
                'total_predictions': sum([p.data_size for p in self.performance_history]),
                'average_accuracy': np.mean([p.accuracy for p in self.performance_history]),
                'accuracy_trend': [p.accuracy for p in self.performance_history],
                'inference_time_trend': [p.inference_time for p in self.performance_history]
            },
            'drift_summary': {
                'total_alerts': len(self.alerts),
                'drift_alerts': len([a for a in self.alerts if a.drift_type in [DriftType.COVARIATE, DriftType.CONCEPT]]),
                'performance_alerts': len([a for a in self.alerts if a.drift_type == DriftType.CONCEPT]),
                'alert_severity_distribution': {
                    'HIGH': len([a for a in self.alerts if a.severity == 'HIGH']),
                    'MEDIUM': len([a for a in self.alerts if a.severity == 'MEDIUM']),
                    'LOW': len([a for a in self.alerts if a.severity == 'LOW'])
                }
            },
            'recommendations': self.generate_recommendations()
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Exported monitoring report to {output_path}")
    
    def generate_recommendations(self) -> List[str]:
        """Generate recommendations based on monitoring results"""
        recommendations = []
        
        if not self.performance_history:
            return ["No performance data available for recommendations"]
        
        # Check accuracy trend
        recent_accuracies = [p.accuracy for p in self.performance_history[-5:]]
        if len(recent_accuracies) >= 2:
            accuracy_trend = np.polyfit(range(len(recent_accuracies)), recent_accuracies, 1)[0]
            
            if accuracy_trend < -0.01:
                recommendations.append("Model accuracy is declining. Consider retraining.")
            elif accuracy_trend > 0.01:
                recommendations.append("Model accuracy is improving. Current training strategy is effective.")
        
        # Check for frequent alerts
        recent_alerts = [a for a in self.alerts if (datetime.now() - a.timestamp).days <= 7]
        if len(recent_alerts) > 5:
            recommendations.append("High number of recent alerts. Review data quality and model stability.")
        
        # Check inference time
        recent_inference_times = [p.inference_time for p in self.performance_history[-5:]]
        avg_inference_time = np.mean(recent_inference_times)
        if avg_inference_time > 1.0:  # More than 1 second
            recommendations.append("High inference time detected. Consider model optimization.")
        
        if not recommendations:
            recommendations.append("Model performance is stable. Continue current monitoring strategy.")
        
        return recommendations

class ModelMonitoringManager:
    """Manager for multiple model monitoring systems"""
    
    def __init__(self):
        self.monitors = {}
        self.monitoring_config = {}
        self.alert_handlers = []
        
        logger.info("Model Monitoring Manager initialized")
    
    def add_model_monitor(self, model_name: str, model_type: str, model_path: str):
        """Add a new model monitor"""
        monitor = ModelMonitoringSystem(model_name, model_type)
        monitor.load_model(model_path)
        self.monitors[model_name] = monitor
        
        logger.info(f"Added monitor for model: {model_name}")
    
    def set_reference_data(self, model_name: str, reference_data: np.ndarray, reference_predictions: np.ndarray):
        """Set reference data for a model"""
        if model_name in self.monitors:
            self.monitors[model_name].set_reference_data(reference_data, reference_predictions)
        else:
            logger.error(f"Model {model_name} not found in monitors")
    
    async def monitor_all_models(self, data_batch: Dict[str, np.ndarray], labels_batch: Optional[Dict[str, np.ndarray]] = None):
        """Monitor all models with new data"""
        results = {}
        
        for model_name, monitor in self.monitors.items():
            try:
                current_data = data_batch.get(model_name)
                current_labels = labels_batch.get(model_name) if labels_batch else None
                
                if current_data is not None:
                    result = await monitor.monitor_batch(current_data, current_labels)
                    results[model_name] = result
                    
                    # Handle alerts
                    await self.handle_alerts(model_name, result.get('alerts', []))
                
            except Exception as e:
                logger.error(f"Error monitoring model {model_name}: {e}")
                results[model_name] = {'error': str(e)}
        
        return results
    
    async def handle_alerts(self, model_name: str, alerts: List[DriftAlert]):
        """Handle alerts from model monitoring"""
        for alert in alerts:
            logger.warning(f"Alert for {model_name}: {alert.description}")
            
            # Send to alert handlers
            for handler in self.alert_handlers:
                try:
                    await handler(alert)
                except Exception as e:
                    logger.error(f"Error in alert handler: {e}")
    
    def add_alert_handler(self, handler):
        """Add alert handler function"""
        self.alert_handlers.append(handler)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get status of all monitors"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'total_models': len(self.monitors),
            'models': {}
        }
        
        for model_name, monitor in self.monitors.items():
            status['models'][model_name] = monitor.get_monitoring_summary()
        
        return status
    
    def export_all_reports(self, output_dir: str):
        """Export monitoring reports for all models"""
        Path(output_dir).mkdir(exist_ok=True)
        
        for model_name, monitor in self.monitors.items():
            report_path = f"{output_dir}/{model_name}_monitoring_report.json"
            monitor.export_monitoring_report(report_path)

def get_model_monitoring_manager() -> ModelMonitoringManager:
    """Get model monitoring manager instance"""
    return ModelMonitoringManager()

def init_model_monitoring_manager() -> ModelMonitoringManager:
    """Initialize model monitoring manager"""
    return ModelMonitoringManager()

# Example usage
if __name__ == "__main__":
    async def main():
        # Initialize monitoring manager
        manager = init_model_monitoring_manager()
        
        # Add model monitors
        manager.add_model_monitor("diabetes_model", "sklearn", "models/diabetes_model.pkl")
        manager.add_model_monitor("heart_disease_model", "sklearn", "models/heart_disease_model.pkl")
        
        # Set reference data (example)
        reference_data = np.random.randn(1000, 10)
        reference_predictions = np.random.randint(0, 2, 1000)
        
        manager.set_reference_data("diabetes_model", reference_data, reference_predictions)
        
        # Monitor with new data
        new_data = {
            "diabetes_model": np.random.randn(100, 10),
            "heart_disease_model": np.random.randn(100, 10)
        }
        
        new_labels = {
            "diabetes_model": np.random.randint(0, 2, 100),
            "heart_disease_model": np.random.randint(0, 2, 100)
        }
        
        results = await manager.monitor_all_models(new_data, new_labels)
        print("Monitoring results:", results)
    
    # Run the monitoring system
    asyncio.run(main()) 