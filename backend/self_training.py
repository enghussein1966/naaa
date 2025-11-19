"""
Self-training module for AI models with feedback loop
"""
import os
import json
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Optional
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
from .logging_config import logger
from .audit import audit_logger


class SelfTrainingModule:
    """Self-training module for AI models with feedback loop"""
    
    def __init__(
        self, 
        models_dir: str = "models", 
        feedback_dir: str = "feedback"
    ):
        """
        Initialize self-training module
        
        Args:
            models_dir: Directory to store trained models
            feedback_dir: Directory to store feedback data
        """
        self.models_dir = models_dir
        self.feedback_dir = feedback_dir
        self.feedback_file = os.path.join(feedback_dir, "feedback_data.json")
        
        # Create directories if they don't exist
        os.makedirs(models_dir, exist_ok=True)
        os.makedirs(feedback_dir, exist_ok=True)
        
        # Load existing feedback data
        self.feedback_data = self._load_feedback_data()
    
    def _load_feedback_data(self) -> List[Dict[str, Any]]:
        """
        Load existing feedback data from file
        
        Returns:
            List of feedback records
        """
        try:
            if os.path.exists(self.feedback_file):
                with open(self.feedback_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logger.error(f"Error loading feedback data: {e}")
            return []
    
    def _save_feedback_data(self):
        """Save feedback data to file"""
        try:
            with open(self.feedback_file, 'w', encoding='utf-8') as f:
                json.dump(self.feedback_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving feedback data: {e}")
    
    def collect_feedback(
        self,
        model_name: str,
        input_data: Dict[str, Any],
        prediction: Dict[str, Any],
        user_correction: Dict[str, Any],
        confidence: float,
        user_id: Optional[int] = None
    ):
        """
        Collect user feedback for model improvement
        
        Args:
            model_name: Name of the model
            input_data: Input data used for prediction
            prediction: Model's prediction
            user_correction: User's correction of the prediction
            confidence: Model's confidence in prediction
            user_id: ID of the user providing feedback
        """
        feedback_record = {
            'timestamp': datetime.now().isoformat(),
            'model_name': model_name,
            'input_data': input_data,
            'original_prediction': prediction,
            'user_correction': user_correction,
            'confidence': confidence,
            'user_id': user_id,
            'processed': False
        }
        
        self.feedback_data.append(feedback_record)
        self._save_feedback_data()
        
        # Log the feedback collection
        audit_logger.log_user_action(
            user_id=user_id or 0,
            action="model_feedback",
            resource_type="model",
            resource_id=None,
            details={
                'model_name': model_name,
                'confidence': confidence
            }
        )
        
        logger.info(f"Feedback collected for model {model_name}")
    
    def get_feedback_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about collected feedback
        
        Returns:
            Dictionary with feedback statistics
        """
        if not self.feedback_data:
            return {
                'total_feedback': 0,
                'models_with_feedback': [],
                'unprocessed_feedback': 0
            }
        
        model_stats = {}
        unprocessed_count = 0
        
        for record in self.feedback_data:
            model_name = record['model_name']
            if model_name not in model_stats:
                model_stats[model_name] = {
                    'count': 0,
                    'avg_confidence': 0,
                    'unprocessed': 0
                }
            
            model_stats[model_name]['count'] += 1
            model_stats[model_name]['avg_confidence'] += record['confidence']
            
            if not record['processed']:
                model_stats[model_name]['unprocessed'] += 1
                unprocessed_count += 1
        
        # Calculate averages
        for model_name in model_stats:
            stats = model_stats[model_name]
            if stats['count'] > 0:
                stats['avg_confidence'] = (
                    float(stats['avg_confidence']) / stats['count']
                )
        
        return {
            'total_feedback': len(self.feedback_data),
            'models_with_feedback': list(model_stats.keys()),
            'model_statistics': model_stats,
            'unprocessed_feedback': unprocessed_count
        }
    
    def prepare_training_data(
        self, model_name: str
    ) -> Optional[Dict[str, Any]]:
        """
        Prepare training data from feedback for a specific model
        
        Args:
            model_name: Name of the model
            
        Returns:
            Dictionary with training data or None if insufficient data
        """
        # Filter feedback for this model
        model_feedback = [
            record for record in self.feedback_data
            if record['model_name'] == model_name and not record['processed']
        ]
        
        if len(model_feedback) < 10:  # Need at least 10 samples
            logger.info(
                f"Insufficient feedback data for {model_name} "
                f"(need 10, have {len(model_feedback)})"
            )
            return None
        
        # Prepare features and labels
        features = []
        labels = []
        
        for record in model_feedback:
            # Extract features from input data
            input_features = self._extract_features(record['input_data'])
            if input_features is not None:
                features.append(input_features)
                # Use user correction as label
                labels.append(record['user_correction'])
        
        if len(features) < 10:
            logger.info(f"Insufficient valid feedback data for {model_name}")
            return None
        
        return {
            'features': np.array(features),
            'labels': np.array(labels),
            'feedback_count': len(features)
        }
    
    def _extract_features(
        self, input_data: Dict[str, Any]
    ) -> Optional[np.ndarray]:
        """
        Extract features from input data for training
        
        Args:
            input_data: Input data dictionary
            
        Returns:
            Numpy array of features or None if invalid
        """
        try:
            if 'lab_values' in input_data:
                # For basic medical analysis, use lab values
                values = list(input_data['lab_values'].values())
                return np.array(values)
            elif 'image' in input_data:
                # For image analysis, we would need to extract features
                # This is a simplified approach
                # Length as simple feature
                return np.array([len(input_data['image'])])
            elif 'time_values' in input_data:
                # For time series, use statistical features
                values_list = list(input_data['time_values'])
                values = np.array(values_list)
                return np.array([
                    np.mean(values),
                    np.std(values),
                    np.min(values),
                    np.max(values),
                    len(values)
                ])
            else:
                return None
        except Exception as e:
            logger.error(f"Error extracting features: {e}")
            return None
    
    def retrain_model(
        self,
        model_name: str,
        model,
        training_data: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Retrain a model with new feedback data
        
        Args:
            model_name: Name of the model
            model: Current model instance
            training_data: Training data prepared from feedback
            
        Returns:
            Dictionary with retraining results or None if failed
        """
        try:
            features = training_data['features']
            labels = training_data['labels']
            
            # Split data for training and validation
            X_train, X_val, y_train, y_val = train_test_split(
                features, labels, test_size=0.2, random_state=42
            )
            
            # Retrain the model
            if hasattr(model, 'partial_fit'):
                # For models that support incremental learning
                model.partial_fit(X_train, y_train)
            elif hasattr(model, 'fit'):
                # For models that need full retraining
                model.fit(X_train, y_train)
            else:
                logger.error(f"Model {model_name} doesn't support retraining")
                return None
            
            # Evaluate the retrained model
            if hasattr(model, 'predict'):
                y_pred = model.predict(X_val)
                accuracy = accuracy_score(y_val, y_pred)
            else:
                accuracy = 0.0
            
            # Save the retrained model
            model_path = os.path.join(
                self.models_dir, f"{model_name}_retrained.pkl"
            )
            joblib.dump(model, model_path)
            
            # Mark feedback as processed
            for record in self.feedback_data:
                if (record['model_name'] == model_name and 
                    not record['processed']
                ):
                    record['processed'] = True
            
            self._save_feedback_data()
            
            result = {
                'model_name': model_name,
                'accuracy': accuracy,
                'samples_used': len(X_train),
                'model_path': model_path,
                'timestamp': datetime.now().isoformat()
            }
            
            # Log the retraining event
            audit_logger.log_model_training(
                model_name=model_name,
                version="retrained",
                training_data_size=len(X_train),
                accuracy=accuracy,
                duration=0.0  # Duration would need to be measured
            )
            
            logger.info(
                f"Model {model_name} retrained with accuracy {accuracy:.4f}"
            )
            return result
            
        except Exception as e:
            logger.error(f"Error retraining model {model_name}: {e}")
            return None
    
    def schedule_retraining(
        self,
        model_name: str,
        model,
        min_feedback: int = 50,
        max_age_days: int = 30
    ) -> Optional[Dict[str, Any]]:
        """
        Schedule retraining based on feedback volume or age
        
        Args:
            model_name: Name of the model
            model: Current model instance
            min_feedback: Minimum feedback count to trigger retraining
            max_age_days: Maximum age in days before retraining
            
        Returns:
            Dictionary with retraining results or None if not triggered
        """
        # Get feedback statistics
        stats = self.get_feedback_statistics()
        model_stats = stats.get('model_statistics', {}).get(model_name, {})
        
        unprocessed = model_stats.get('unprocessed', 0)
        last_retrain = self._get_last_retrain_time(model_name)
        days_since_retrain = (
            datetime.now() - last_retrain
        ).days if last_retrain else float('inf')
        
        # Check if retraining should be triggered
        should_retrain = (
            unprocessed >= min_feedback or 
            days_since_retrain >= max_age_days
        )
        
        if should_retrain:
            logger.info(f"Scheduling retraining for model {model_name}")
            
            # Prepare training data
            training_data = self.prepare_training_data(model_name)
            if training_data:
                # Retrain the model
                result = self.retrain_model(model_name, model, training_data)
                return result
        
        return None
    
    def _get_last_retrain_time(self, model_name: str) -> Optional[datetime]:
        """
        Get the last retraining time for a model
        
        Args:
            model_name: Name of the model
            
        Returns:
            Last retraining datetime or None
        """
        try:
            model_path = os.path.join(
                self.models_dir, f"{model_name}_retrained.pkl"
            )
            if os.path.exists(model_path):
                mtime = os.path.getmtime(model_path)
                return datetime.fromtimestamp(mtime)
            return None
        except Exception as e:
            logger.error(
                f"Error getting last retrain time for {model_name}: {e}"
            )
            return None
    
    def get_model_performance_history(
        self, model_name: str
    ) -> List[Dict[str, Any]]:
        """
        Get performance history for a model
        
        Args:
            model_name: Name of the model
            
        Returns:
            List of performance records
        """
        # This would typically query a database of model performance metrics
        # For now, we'll return a simplified history
        return [
            {
                'timestamp': datetime.now().isoformat(),
                'accuracy': 0.85,
                'samples': 1000,
                'version': 'initial'
            }
        ]


# Global self-training module instance
self_training_module = SelfTrainingModule()


def collect_model_feedback(
    model_name: str,
    input_data: Dict[str, Any],
    prediction: Dict[str, Any],
    user_correction: Dict[str, Any],
    confidence: float,
    user_id: Optional[int] = None
):
    """
    Collect feedback for model improvement
    
    Args:
        model_name: Name of the model
        input_data: Input data used for prediction
        prediction: Model's prediction
        user_correction: User's correction of the prediction
        confidence: Model's confidence in prediction
        user_id: ID of the user providing feedback
    """
    self_training_module.collect_feedback(
        model_name=model_name,
        input_data=input_data,
        prediction=prediction,
        user_correction=user_correction,
        confidence=confidence,
        user_id=user_id
    )