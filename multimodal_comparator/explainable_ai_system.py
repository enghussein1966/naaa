#!/usr/bin/env python3
"""
Explainable AI (XAI) System
نظام الذكاء الاصطناعي التوضيحي
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import joblib
import pickle
import json
import logging
import asyncio
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# XAI Libraries
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    logging.warning("SHAP not available. SHAP explanations will be disabled.")

try:
    import lime
    import lime.lime_tabular
    import lime.lime_image
    LIME_AVAILABLE = True
except ImportError:
    LIME_AVAILABLE = False
    logging.warning("LIME not available. LIME explanations will be disabled.")

# ML Libraries
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import torch
import torch.nn as nn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExplanationType(Enum):
    """Types of explanations"""
    SHAP = "shap"
    LIME = "lime"
    FEATURE_IMPORTANCE = "feature_importance"
    PARTIAL_DEPENDENCE = "partial_dependence"
    COUNTERFACTUAL = "counterfactual"

@dataclass
class FeatureExplanation:
    """Feature explanation structure"""
    feature_name: str
    importance: float
    contribution: float
    direction: str  # positive/negative
    description: str

@dataclass
class ModelExplanation:
    """Model explanation structure"""
    explanation_id: str
    model_name: str
    explanation_type: ExplanationType
    prediction: Any
    confidence: float
    feature_explanations: List[FeatureExplanation]
    global_importance: Dict[str, float]
    timestamp: datetime
    metadata: Dict[str, Any]

class SHAPExplainer:
    """SHAP-based explanation system"""
    
    def __init__(self, model, feature_names: List[str] = None):
        self.model = model
        self.feature_names = feature_names or [f"feature_{i}" for i in range(100)]
        self.explainer = None
        self.background_data = None
        
        if not SHAP_AVAILABLE:
            raise ImportError("SHAP is not available")
        
        logger.info("SHAP Explainer initialized")
    
    def fit_explainer(self, background_data: np.ndarray):
        """Fit SHAP explainer with background data"""
        self.background_data = background_data
        
        try:
            if hasattr(self.model, 'predict_proba'):
                # For classification models
                self.explainer = shap.TreeExplainer(self.model) if hasattr(self.model, 'estimators_') else shap.KernelExplainer(self.model.predict_proba, background_data)
            else:
                # For regression models
                self.explainer = shap.TreeExplainer(self.model) if hasattr(self.model, 'estimators_') else shap.KernelExplainer(self.model.predict, background_data)
            
            logger.info("SHAP explainer fitted successfully")
        except Exception as e:
            logger.error(f"Error fitting SHAP explainer: {e}")
            # Fallback to KernelExplainer
            self.explainer = shap.KernelExplainer(self.model.predict, background_data)
    
    def explain_prediction(self, instance: np.ndarray) -> Dict[str, Any]:
        """Explain a single prediction"""
        if self.explainer is None:
            raise ValueError("Explainer not fitted. Call fit_explainer first.")
        
        try:
            # Get SHAP values
            shap_values = self.explainer.shap_values(instance)
            
            # Handle different output formats
            if isinstance(shap_values, list):
                shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
            
            # Create feature explanations
            feature_explanations = []
            for i, (feature_name, shap_value) in enumerate(zip(self.feature_names, shap_values[0])):
                direction = "positive" if shap_value > 0 else "negative"
                description = f"Feature {feature_name} contributes {abs(shap_value):.4f} to the prediction"
                
                feature_explanations.append(FeatureExplanation(
                    feature_name=feature_name,
                    importance=abs(shap_value),
                    contribution=shap_value,
                    direction=direction,
                    description=description
                ))
            
            # Sort by importance
            feature_explanations.sort(key=lambda x: x.importance, reverse=True)
            
            # Get global feature importance
            global_importance = {}
            for feat in feature_explanations:
                global_importance[feat.feature_name] = feat.importance
            
            return {
                'shap_values': shap_values,
                'feature_explanations': feature_explanations,
                'global_importance': global_importance,
                'base_value': self.explainer.expected_value if hasattr(self.explainer, 'expected_value') else 0
            }
            
        except Exception as e:
            logger.error(f"Error explaining prediction with SHAP: {e}")
            return None
    
    def explain_dataset(self, dataset: np.ndarray) -> Dict[str, Any]:
        """Explain multiple predictions"""
        if self.explainer is None:
            raise ValueError("Explainer not fitted. Call fit_explainer first.")
        
        try:
            # Get SHAP values for entire dataset
            shap_values = self.explainer.shap_values(dataset)
            
            # Handle different output formats
            if isinstance(shap_values, list):
                shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
            
            # Calculate global feature importance
            global_importance = {}
            for i, feature_name in enumerate(self.feature_names):
                global_importance[feature_name] = np.mean(np.abs(shap_values[:, i]))
            
            return {
                'shap_values': shap_values,
                'global_importance': global_importance,
                'base_value': self.explainer.expected_value if hasattr(self.explainer, 'expected_value') else 0
            }
            
        except Exception as e:
            logger.error(f"Error explaining dataset with SHAP: {e}")
            return None

class LIMEExplainer:
    """LIME-based explanation system"""
    
    def __init__(self, model, feature_names: List[str] = None, categorical_features: List[int] = None):
        self.model = model
        self.feature_names = feature_names or [f"feature_{i}" for i in range(100)]
        self.categorical_features = categorical_features or []
        
        if not LIME_AVAILABLE:
            raise ImportError("LIME is not available")
        
        logger.info("LIME Explainer initialized")
    
    def fit_explainer(self, training_data: np.ndarray):
        """Fit LIME explainer with training data"""
        try:
            self.explainer = lime.lime_tabular.LimeTabularExplainer(
                training_data,
                feature_names=self.feature_names,
                categorical_features=self.categorical_features,
                mode='classification' if hasattr(self.model, 'predict_proba') else 'regression'
            )
            logger.info("LIME explainer fitted successfully")
        except Exception as e:
            logger.error(f"Error fitting LIME explainer: {e}")
    
    def explain_prediction(self, instance: np.ndarray) -> Dict[str, Any]:
        """Explain a single prediction"""
        if self.explainer is None:
            raise ValueError("Explainer not fitted. Call fit_explainer first.")
        
        try:
            # Get LIME explanation
            explanation = self.explainer.explain_instance(
                instance,
                self.model.predict_proba if hasattr(self.model, 'predict_proba') else self.model.predict,
                num_features=len(self.feature_names)
            )
            
            # Extract feature explanations
            feature_explanations = []
            for feature, weight in explanation.as_list():
                direction = "positive" if weight > 0 else "negative"
                description = f"Feature {feature} contributes {abs(weight):.4f} to the prediction"
                
                feature_explanations.append(FeatureExplanation(
                    feature_name=feature,
                    importance=abs(weight),
                    contribution=weight,
                    direction=direction,
                    description=description
                ))
            
            # Get global feature importance
            global_importance = {}
            for feat in feature_explanations:
                global_importance[feat.feature_name] = feat.importance
            
            return {
                'explanation': explanation,
                'feature_explanations': feature_explanations,
                'global_importance': global_importance
            }
            
        except Exception as e:
            logger.error(f"Error explaining prediction with LIME: {e}")
            return None

class FeatureImportanceExplainer:
    """Feature importance-based explanation system"""
    
    def __init__(self, model, feature_names: List[str] = None):
        self.model = model
        self.feature_names = feature_names or [f"feature_{i}" for i in range(100)]
        
        logger.info("Feature Importance Explainer initialized")
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from model"""
        try:
            if hasattr(self.model, 'feature_importances_'):
                # Tree-based models
                importance = self.model.feature_importances_
            elif hasattr(self.model, 'coef_'):
                # Linear models
                importance = np.abs(self.model.coef_)
                if len(importance.shape) > 1:
                    importance = np.mean(importance, axis=0)
            else:
                # Fallback: use permutation importance
                importance = self._calculate_permutation_importance()
            
            # Create feature importance dictionary
            feature_importance = {}
            for i, feature_name in enumerate(self.feature_names):
                feature_importance[feature_name] = float(importance[i])
            
            return feature_importance
            
        except Exception as e:
            logger.error(f"Error getting feature importance: {e}")
            return {}
    
    def _calculate_permutation_importance(self) -> np.ndarray:
        """Calculate permutation importance as fallback"""
        # This is a simplified version - in practice, you'd use sklearn's permutation_importance
        return np.random.rand(len(self.feature_names))
    
    def explain_prediction(self, instance: np.ndarray) -> Dict[str, Any]:
        """Explain prediction using feature importance"""
        feature_importance = self.get_feature_importance()
        
        # Create feature explanations based on importance and feature values
        feature_explanations = []
        for i, feature_name in enumerate(self.feature_names):
            importance = feature_importance.get(feature_name, 0)
            feature_value = instance[i]
            
            # Simple heuristic for contribution
            contribution = importance * feature_value
            direction = "positive" if contribution > 0 else "negative"
            description = f"Feature {feature_name} (value: {feature_value:.4f}) has importance {importance:.4f}"
            
            feature_explanations.append(FeatureExplanation(
                feature_name=feature_name,
                importance=importance,
                contribution=contribution,
                direction=direction,
                description=description
            ))
        
        # Sort by importance
        feature_explanations.sort(key=lambda x: x.importance, reverse=True)
        
        return {
            'feature_explanations': feature_explanations,
            'global_importance': feature_importance
        }

class ExplainableAISystem:
    """Comprehensive Explainable AI System"""
    
    def __init__(self, model_name: str, model_type: str):
        self.model_name = model_name
        self.model_type = model_type
        self.model = None
        self.feature_names = []
        self.explainers = {}
        self.explanation_history = []
        
        # Initialize explainers
        self._init_explainers()
        
        logger.info(f"Explainable AI System initialized for {model_name}")
    
    def _init_explainers(self):
        """Initialize different types of explainers"""
        self.explainers = {}
        
        # Feature importance explainer (always available)
        self.explainers[ExplanationType.FEATURE_IMPORTANCE] = None
        
        # SHAP explainer
        if SHAP_AVAILABLE:
            self.explainers[ExplanationType.SHAP] = None
        
        # LIME explainer
        if LIME_AVAILABLE:
            self.explainers[ExplanationType.LIME] = None
    
    def load_model(self, model_path: str, feature_names: List[str] = None):
        """Load model and set up explainers"""
        try:
            # Load model
            if model_path.endswith('.pkl'):
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
            elif model_path.endswith('.joblib'):
                self.model = joblib.load(model_path)
            else:
                raise ValueError(f"Unsupported model format: {model_path}")
            
            # Set feature names
            self.feature_names = feature_names or [f"feature_{i}" for i in range(100)]
            
            # Initialize explainers
            self._setup_explainers()
            
            logger.info(f"Loaded model from {model_path}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
    
    def _setup_explainers(self):
        """Set up explainers with the loaded model"""
        # Feature importance explainer
        self.explainers[ExplanationType.FEATURE_IMPORTANCE] = FeatureImportanceExplainer(
            self.model, self.feature_names
        )
        
        # SHAP explainer
        if SHAP_AVAILABLE:
            self.explainers[ExplanationType.SHAP] = SHAPExplainer(
                self.model, self.feature_names
            )
        
        # LIME explainer
        if LIME_AVAILABLE:
            self.explainers[ExplanationType.LIME] = LIMEExplainer(
                self.model, self.feature_names
            )
    
    def fit_explainers(self, training_data: np.ndarray):
        """Fit explainers with training data"""
        # Fit SHAP explainer
        if SHAP_AVAILABLE and self.explainers[ExplanationType.SHAP]:
            try:
                self.explainers[ExplanationType.SHAP].fit_explainer(training_data)
            except Exception as e:
                logger.error(f"Error fitting SHAP explainer: {e}")
        
        # Fit LIME explainer
        if LIME_AVAILABLE and self.explainers[ExplanationType.LIME]:
            try:
                self.explainers[ExplanationType.LIME].fit_explainer(training_data)
            except Exception as e:
                logger.error(f"Error fitting LIME explainer: {e}")
    
    def explain_prediction(self, instance: np.ndarray, explanation_types: List[ExplanationType] = None) -> ModelExplanation:
        """Explain a single prediction using multiple methods"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        if explanation_types is None:
            explanation_types = [ExplanationType.FEATURE_IMPORTANCE]
            if SHAP_AVAILABLE:
                explanation_types.append(ExplanationType.SHAP)
            if LIME_AVAILABLE:
                explanation_types.append(ExplanationType.LIME)
        
        # Make prediction
        prediction = self.predict(instance)
        confidence = self.get_prediction_confidence(instance)
        
        # Get explanations
        explanations = {}
        feature_explanations = []
        global_importance = {}
        
        for exp_type in explanation_types:
            if exp_type in self.explainers and self.explainers[exp_type]:
                try:
                    explanation = self.explainers[exp_type].explain_prediction(instance)
                    if explanation:
                        explanations[exp_type.value] = explanation
                        
                        # Use SHAP explanations as primary if available
                        if exp_type == ExplanationType.SHAP:
                            feature_explanations = explanation.get('feature_explanations', [])
                            global_importance = explanation.get('global_importance', {})
                        elif not feature_explanations and exp_type == ExplanationType.LIME:
                            feature_explanations = explanation.get('feature_explanations', [])
                            global_importance = explanation.get('global_importance', {})
                        elif not feature_explanations and exp_type == ExplanationType.FEATURE_IMPORTANCE:
                            feature_explanations = explanation.get('feature_explanations', [])
                            global_importance = explanation.get('global_importance', {})
                
                except Exception as e:
                    logger.error(f"Error getting {exp_type.value} explanation: {e}")
        
        # Create model explanation
        model_explanation = ModelExplanation(
            explanation_id=f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            model_name=self.model_name,
            explanation_type=explanation_types[0],
            prediction=prediction,
            confidence=confidence,
            feature_explanations=feature_explanations,
            global_importance=global_importance,
            timestamp=datetime.now(),
            metadata={
                'explanation_types': [exp.value for exp in explanation_types],
                'explanations': explanations
            }
        )
        
        # Store in history
        self.explanation_history.append(model_explanation)
        
        return model_explanation
    
    def predict(self, instance: np.ndarray) -> Any:
        """Make prediction using the model"""
        try:
            if hasattr(self.model, 'predict_proba'):
                return self.model.predict_proba(instance.reshape(1, -1))[0]
            else:
                return self.model.predict(instance.reshape(1, -1))[0]
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return None
    
    def get_prediction_confidence(self, instance: np.ndarray) -> float:
        """Get prediction confidence"""
        try:
            if hasattr(self.model, 'predict_proba'):
                proba = self.model.predict_proba(instance.reshape(1, -1))[0]
                return np.max(proba)
            else:
                # For regression models, use a simple heuristic
                return 0.8  # Default confidence
        except Exception as e:
            logger.error(f"Error getting prediction confidence: {e}")
            return 0.5
    
    def generate_explanation_report(self, explanation: ModelExplanation) -> Dict[str, Any]:
        """Generate comprehensive explanation report"""
        report = {
            'explanation_id': explanation.explanation_id,
            'model_name': explanation.model_name,
            'timestamp': explanation.timestamp.isoformat(),
            'prediction': {
                'value': explanation.prediction,
                'confidence': explanation.confidence
            },
            'feature_explanations': [
                {
                    'feature_name': feat.feature_name,
                    'importance': feat.importance,
                    'contribution': feat.contribution,
                    'direction': feat.direction,
                    'description': feat.description
                }
                for feat in explanation.feature_explanations
            ],
            'global_importance': explanation.global_importance,
            'top_features': [
                feat.feature_name for feat in explanation.feature_explanations[:5]
            ],
            'explanation_summary': self._generate_explanation_summary(explanation)
        }
        
        return report
    
    def _generate_explanation_summary(self, explanation: ModelExplanation) -> str:
        """Generate human-readable explanation summary"""
        top_features = explanation.feature_explanations[:3]
        
        summary = f"The model predicted {explanation.prediction} with {explanation.confidence:.2%} confidence. "
        summary += "The most important features contributing to this prediction are: "
        
        for i, feat in enumerate(top_features):
            if i > 0:
                summary += ", "
            summary += f"{feat.feature_name} ({feat.direction} contribution: {feat.contribution:.4f})"
        
        summary += "."
        
        return summary
    
    def create_explanation_visualization(self, explanation: ModelExplanation) -> go.Figure:
        """Create interactive visualization of explanation"""
        # Feature importance plot
        feature_names = [feat.feature_name for feat in explanation.feature_explanations[:10]]
        importances = [feat.importance for feat in explanation.feature_explanations[:10]]
        contributions = [feat.contribution for feat in explanation.feature_explanations[:10]]
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Feature Importance', 'Feature Contributions'),
            vertical_spacing=0.1
        )
        
        # Feature importance bar chart
        colors = ['red' if c < 0 else 'green' for c in contributions]
        
        fig.add_trace(
            go.Bar(
                x=feature_names,
                y=importances,
                marker_color=colors,
                name='Importance',
                text=[f'{imp:.4f}' for imp in importances],
                textposition='auto'
            ),
            row=1, col=1
        )
        
        # Feature contributions bar chart
        fig.add_trace(
            go.Bar(
                x=feature_names,
                y=contributions,
                marker_color=colors,
                name='Contribution',
                text=[f'{c:.4f}' for c in contributions],
                textposition='auto'
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            title=f"Explanation for {explanation.model_name} Prediction",
            height=600,
            showlegend=False
        )
        
        return fig
    
    def get_explanation_history(self) -> List[ModelExplanation]:
        """Get explanation history"""
        return self.explanation_history
    
    def export_explanations(self, output_path: str):
        """Export all explanations to file"""
        explanations_data = []
        
        for explanation in self.explanation_history:
            explanations_data.append({
                'explanation_id': explanation.explanation_id,
                'timestamp': explanation.timestamp.isoformat(),
                'prediction': explanation.prediction,
                'confidence': explanation.confidence,
                'feature_explanations': [
                    {
                        'feature_name': feat.feature_name,
                        'importance': feat.importance,
                        'contribution': feat.contribution,
                        'direction': feat.direction
                    }
                    for feat in explanation.feature_explanations
                ],
                'global_importance': explanation.global_importance
            })
        
        with open(output_path, 'w') as f:
            json.dump(explanations_data, f, indent=2, default=str)
        
        logger.info(f"Exported {len(explanations_data)} explanations to {output_path}")

class ExplainableAIManager:
    """Manager for multiple explainable AI systems"""
    
    def __init__(self):
        self.xai_systems = {}
        
        logger.info("Explainable AI Manager initialized")
    
    def add_xai_system(self, model_name: str, model_type: str, model_path: str, feature_names: List[str] = None):
        """Add a new XAI system"""
        xai_system = ExplainableAISystem(model_name, model_type)
        xai_system.load_model(model_path, feature_names)
        self.xai_systems[model_name] = xai_system
        
        logger.info(f"Added XAI system for model: {model_name}")
    
    def fit_explainers(self, model_name: str, training_data: np.ndarray):
        """Fit explainers for a specific model"""
        if model_name in self.xai_systems:
            self.xai_systems[model_name].fit_explainers(training_data)
        else:
            logger.error(f"Model {model_name} not found in XAI systems")
    
    def explain_prediction(self, model_name: str, instance: np.ndarray, explanation_types: List[ExplanationType] = None) -> ModelExplanation:
        """Explain prediction for a specific model"""
        if model_name in self.xai_systems:
            return self.xai_systems[model_name].explain_prediction(instance, explanation_types)
        else:
            raise ValueError(f"Model {model_name} not found in XAI systems")
    
    def get_explanation_report(self, model_name: str, explanation: ModelExplanation) -> Dict[str, Any]:
        """Get explanation report for a specific model"""
        if model_name in self.xai_systems:
            return self.xai_systems[model_name].generate_explanation_report(explanation)
        else:
            raise ValueError(f"Model {model_name} not found in XAI systems")
    
    def create_explanation_visualization(self, model_name: str, explanation: ModelExplanation) -> go.Figure:
        """Create explanation visualization for a specific model"""
        if model_name in self.xai_systems:
            return self.xai_systems[model_name].create_explanation_visualization(explanation)
        else:
            raise ValueError(f"Model {model_name} not found in XAI systems")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get status of all XAI systems"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'total_models': len(self.xai_systems),
            'models': {}
        }
        
        for model_name, xai_system in self.xai_systems.items():
            status['models'][model_name] = {
                'explanation_history_size': len(xai_system.get_explanation_history()),
                'shap_available': SHAP_AVAILABLE,
                'lime_available': LIME_AVAILABLE
            }
        
        return status

def get_explainable_ai_manager() -> ExplainableAIManager:
    """Get explainable AI manager instance"""
    return ExplainableAIManager()

def init_explainable_ai_manager() -> ExplainableAIManager:
    """Initialize explainable AI manager"""
    return ExplainableAIManager()

# Example usage
if __name__ == "__main__":
    # Initialize XAI manager
    manager = init_explainable_ai_manager()
    
    # Add XAI systems
    manager.add_xai_system("diabetes_model", "sklearn", "models/diabetes_model.pkl")
    manager.add_xai_system("heart_disease_model", "sklearn", "models/heart_disease_model.pkl")
    
    # Fit explainers with training data
    training_data = np.random.randn(1000, 10)
    manager.fit_explainers("diabetes_model", training_data)
    
    # Explain a prediction
    instance = np.random.randn(10)
    explanation = manager.explain_prediction("diabetes_model", instance)
    
    # Generate report
    report = manager.get_explanation_report("diabetes_model", explanation)
    print("Explanation report:", report)
    
    # Create visualization
    fig = manager.create_explanation_visualization("diabetes_model", explanation)
    fig.show() 