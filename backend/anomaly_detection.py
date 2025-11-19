"""
Anomaly Detection Engine for Medical AI System
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from enum import Enum
from .logging_config import logger
from .audit import audit_logger
from .rbac import rbac_manager, Permission


class AnomalyType(Enum):
    """Types of anomalies that can be detected"""
    STATISTICAL = "statistical"
    MACHINE_LEARNING = "ml"
    CLUSTERING = "clustering"
    THRESHOLD = "threshold"


class AnomalyDetectionEngine:
    """Engine for detecting anomalies in medical data"""
    
    def __init__(self):
        """Initialize anomaly detection engine"""
        self.models = {}
        self.scalers = {}
        self.thresholds = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize anomaly detection models"""
        # Statistical model (using z-score)
        self.models['statistical'] = None
        
        # Machine learning model (Isolation Forest)
        self.models['ml'] = IsolationForest(
            contamination=0.1,  # 10% of data is expected to be anomalous
            random_state=42
        )
        
        # Clustering model (DBSCAN)
        self.models['clustering'] = DBSCAN(eps=0.5, min_samples=5)
        
        # Threshold-based detection
        self.models['threshold'] = None
    
    def detect_anomalies_statistical(
        self, 
        data: List[float], 
        threshold: float = 3.0
    ) -> Dict[str, Any]:
        """
        Detect anomalies using statistical methods (z-score)
        
        Args:
            data: List of numerical values
            threshold: Z-score threshold for anomaly detection
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Convert to numpy array
            values = np.array(data)
            
            # Calculate z-scores
            mean = np.mean(values)
            std = np.std(values)
            z_scores = np.abs((values - mean) / std)
            
            # Identify anomalies
            anomaly_indices = np.where(z_scores > threshold)[0]
            anomaly_values = values[anomaly_indices]
            anomaly_scores = z_scores[anomaly_indices]
            
            # Calculate statistics
            normal_range = {
                'min': mean - (threshold * std),
                'max': mean + (threshold * std)
            }
            
            result = {
                'method': 'statistical',
                'anomalies_detected': len(anomaly_indices) > 0,
                'anomaly_count': len(anomaly_indices),
                'anomaly_indices': anomaly_indices.tolist(),
                'anomaly_values': anomaly_values.tolist(),
                'anomaly_scores': anomaly_scores.tolist(),
                'normal_range': normal_range,
                'mean': float(mean),
                'std': float(std),
                'threshold': threshold
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in statistical anomaly detection: {e}")
            return {
                'method': 'statistical',
                'anomalies_detected': False,
                'error': str(e)
            }
    
    def detect_anomalies_ml(
        self, 
        data: List[List[float]], 
        contamination: float = 0.1
    ) -> Dict[str, Any]:
        """
        Detect anomalies using machine learning (Isolation Forest)
        
        Args:
            data: 2D list of numerical values (samples x features)
            contamination: Expected proportion of anomalies
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Convert to numpy array
            X = np.array(data)
            
            # Standardize the data
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Fit the model
            model = IsolationForest(
                contamination=contamination,
                random_state=42
            )
            model.fit(X_scaled)
            
            # Predict anomalies
            predictions = model.predict(X_scaled)
            anomaly_scores = model.decision_function(X_scaled)
            
            # Identify anomalies (-1 indicates anomaly)
            anomaly_indices = np.where(predictions == -1)[0]
            anomaly_scores_anomalous = anomaly_scores[anomaly_indices]
            
            result = {
                'method': 'ml',
                'anomalies_detected': len(anomaly_indices) > 0,
                'anomaly_count': len(anomaly_indices),
                'anomaly_indices': anomaly_indices.tolist(),
                'anomaly_scores': anomaly_scores_anomalous.tolist(),
                'contamination': contamination,
                'model_params': {
                    'n_samples': len(X),
                    'n_features': len(X[0]) if len(X) > 0 else 0
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in ML anomaly detection: {e}")
            return {
                'method': 'ml',
                'anomalies_detected': False,
                'error': str(e)
            }
    
    def detect_anomalies_clustering(
        self, 
        data: List[List[float]], 
        eps: float = 0.5, 
        min_samples: int = 5
    ) -> Dict[str, Any]:
        """
        Detect anomalies using clustering (DBSCAN)
        
        Args:
            data: 2D list of numerical values (samples x features)
            eps: Maximum distance between samples for neighborhood
            min_samples: Minimum number of samples in a neighborhood
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Convert to numpy array
            X = np.array(data)
            
            # Standardize the data
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Apply DBSCAN
            model = DBSCAN(eps=eps, min_samples=min_samples)
            cluster_labels = model.fit_predict(X_scaled)
            
            # Points labeled as -1 are considered noise/anomalies
            anomaly_indices = np.where(cluster_labels == -1)[0]
            
            result = {
                'method': 'clustering',
                'anomalies_detected': len(anomaly_indices) > 0,
                'anomaly_count': len(anomaly_indices),
                'anomaly_indices': anomaly_indices.tolist(),
                'cluster_labels': cluster_labels.tolist(),
                'eps': eps,
                'min_samples': min_samples,
                'n_clusters': len(set(cluster_labels)) - (
                    1 if -1 in cluster_labels else 0
                )
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in clustering anomaly detection: {e}")
            return {
                'method': 'clustering',
                'anomalies_detected': False,
                'error': str(e)
            }
    
    def detect_anomalies_threshold(
        self, 
        data: List[float], 
        lower_bound: float, 
        upper_bound: float
    ) -> Dict[str, Any]:
        """
        Detect anomalies using threshold-based approach
        
        Args:
            data: List of numerical values
            lower_bound: Lower threshold for normal values
            upper_bound: Upper threshold for normal values
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Convert to numpy array
            values = np.array(data)
            
            # Identify values outside bounds
            below_threshold = values < lower_bound
            above_threshold = values > upper_bound
            anomaly_mask = below_threshold | above_threshold
            
            anomaly_indices = np.where(anomaly_mask)[0]
            anomaly_values = values[anomaly_indices]
            
            result = {
                'method': 'threshold',
                'anomalies_detected': len(anomaly_indices) > 0,
                'anomaly_count': len(anomaly_indices),
                'anomaly_indices': anomaly_indices.tolist(),
                'anomaly_values': anomaly_values.tolist(),
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'normal_range': [lower_bound, upper_bound]
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in threshold anomaly detection: {e}")
            return {
                'method': 'threshold',
                'anomalies_detected': False,
                'error': str(e)
            }
    
    def detect_medical_anomalies(
        self,
        patient_data: Dict[str, Any],
        method: str = 'statistical',
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Detect anomalies in medical patient data
        
        Args:
            patient_data: Dictionary containing patient medical data
            method: Detection method to use
            user_id: ID of the user requesting detection
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Check user permission
            if user_id and not rbac_manager.check_permission(
                user_id, Permission.VIEW_ALL_RECORDS
            ):
                raise PermissionError(
                    "User does not have permission to detect anomalies"
                )
            
            # Extract relevant data
            lab_values = patient_data.get('lab_values', {})
            vital_signs = patient_data.get('vital_signs', {})
            
            # Combine all numerical values
            all_values = []
            value_labels = []
            
            # Add lab values
            for key, value in lab_values.items():
                if isinstance(value, (int, float)):
                    all_values.append(float(value))
                    value_labels.append(f"lab_{key}")
            
            # Add vital signs
            for key, value in vital_signs.items():
                if isinstance(value, (int, float)):
                    all_values.append(float(value))
                    value_labels.append(f"vital_{key}")
            
            if not all_values:
                return {
                    'success': False,
                    'error': 'No numerical data found for anomaly detection'
                }
            
            # Perform anomaly detection based on method
            if method == 'statistical':
                result = self.detect_anomalies_statistical(all_values)
            elif method == 'ml':
                # For ML method, we need 2D data, so we'll reshape
                data_2d = [[val] for val in all_values]
                result = self.detect_anomalies_ml(data_2d)
            elif method == 'clustering':
                # For clustering, we need 2D data
                data_2d = [[val] for val in all_values]
                result = self.detect_anomalies_clustering(data_2d)
            elif method == 'threshold':
                # For threshold method, we need bounds
                # We'll use some default bounds for demonstration
                # In a real system, these would come from medical guidelines
                mean_val = np.mean(all_values)
                std_val = np.std(all_values)
                lower_bound = float(mean_val - (2 * std_val))
                upper_bound = float(mean_val + (2 * std_val))
                result = self.detect_anomalies_threshold(
                    all_values, 
                    lower_bound, 
                    upper_bound
                )
            else:
                # Default to statistical method
                result = self.detect_anomalies_statistical(all_values)
            
            # Add patient-specific information
            result['patient_id'] = patient_data.get('patient_id')
            result['timestamp'] = datetime.now().isoformat()
            result['value_labels'] = value_labels
            
            # If anomalies were detected, add detailed information
            if result.get('anomalies_detected', False):
                anomalous_labels = []
                if 'anomaly_indices' in result:
                    for idx in result['anomaly_indices']:
                        if idx < len(value_labels):
                            anomalous_labels.append(value_labels[idx])
                
                result['anomalous_labels'] = anomalous_labels
                
                # Log the anomaly detection
                audit_logger.log_user_action(
                    user_id=user_id or 0,
                    action="detect_anomalies",
                    resource_type="patient_data",
                    resource_id=patient_data.get('patient_id'),
                    details={
                        'method': method,
                        'anomaly_count': result.get('anomaly_count', 0),
                        'anomalous_values': anomalous_labels
                    }
                )
            
            return {
                'success': True,
                'result': result
            }
            
        except PermissionError as e:
            logger.warning(f"Permission error in anomaly detection: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error in medical anomaly detection: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_normal_ranges(self, test_name: str) -> Optional[Dict[str, Any]]:
        """
        Get normal ranges for common medical tests
        
        Args:
            test_name: Name of the medical test
            
        Returns:
            Dictionary with normal ranges or None if not found
        """
        # Normal ranges for common medical tests (in Arabic and English)
        normal_ranges = {
            # Blood tests
            'glucose': {'min': 70, 'max': 100, 'unit': 'mg/dL'},
            'glucose_fasting': {'min': 70, 'max': 100, 'unit': 'mg/dL'},
            'glucose_random': {'min': 70, 'max': 140, 'unit': 'mg/dL'},
            'cholesterol_total': {'min': 125, 'max': 200, 'unit': 'mg/dL'},
            'cholesterol_ldl': {'min': 0, 'max': 100, 'unit': 'mg/dL'},
            'cholesterol_hdl': {'min': 40, 'max': 60, 'unit': 'mg/dL'},
            'triglycerides': {'min': 0, 'max': 150, 'unit': 'mg/dL'},
            'hemoglobin': {'min': 12, 'max': 16, 'unit': 'g/dL'},
            'hematocrit': {'min': 36, 'max': 46, 'unit': '%'},
            'platelets': {'min': 150000, 'max': 450000, 'unit': 'cells/μL'},
            'white_blood_cells': {
                'min': 4000,
                'max': 11000,
                'unit': 'cells/μL'
            },
            'red_blood_cells': {'min': 4.2, 'max': 5.4, 'unit': 'million/μL'},
            
            # Vital signs
            'blood_pressure_systolic': {'min': 90, 'max': 120, 'unit': 'mmHg'},
            'blood_pressure_diastolic': {'min': 60, 'max': 80, 'unit': 'mmHg'},
            'heart_rate': {'min': 60, 'max': 100, 'unit': 'bpm'},
            'respiratory_rate': {'min': 12, 'max': 20, 'unit': 'breaths/min'},
            'temperature': {'min': 36.1, 'max': 37.2, 'unit': '°C'},
            'oxygen_saturation': {'min': 95, 'max': 100, 'unit': '%'},
            
            # Liver function
            'alt': {'min': 7, 'max': 55, 'unit': 'U/L'},
            'ast': {'min': 8, 'max': 48, 'unit': 'U/L'},
            'bilirubin_total': {'min': 0.1, 'max': 1.2, 'unit': 'mg/dL'},
            'albumin': {'min': 3.5, 'max': 5.5, 'unit': 'g/dL'},
            
            # Kidney function
            'creatinine': {'min': 0.6, 'max': 1.2, 'unit': 'mg/dL'},
            'bun': {'min': 7, 'max': 20, 'unit': 'mg/dL'},
            'egfr': {'min': 90, 'max': float('inf'), 'unit': 'mL/min/1.73m²'},
        }
        
        return normal_ranges.get(test_name.lower())
    
    def alert_on_anomalies(
        self, 
        detection_result: Dict[str, Any], 
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate alerts for detected anomalies
        
        Args:
            detection_result: Results from anomaly detection
            user_id: ID of the user to notify
            
        Returns:
            Dictionary with alert information
        """
        try:
            if not detection_result.get('anomalies_detected', False):
                return {
                    'alert_generated': False,
                    'message': 'No anomalies detected'
                }
            
            # Extract anomaly information
            anomaly_count = detection_result.get('anomaly_count', 0)
            anomalous_labels = detection_result.get('anomalous_labels', [])
            anomaly_values = detection_result.get('anomaly_values', [])
            normal_ranges = {}
            
            # Get normal ranges for anomalous values
            for label in anomalous_labels:
                test_name = label.replace('lab_', '').replace('vital_', '')
                range_info = self.get_normal_ranges(test_name)
                if range_info:
                    normal_ranges[test_name] = range_info
            
            # Create alert message
            if anomaly_count == 1:
                alert_message = "تم اكتشاف قيمة غير طبيعية في فحص المريض"
            else:
                alert_message = (
                    f"تم اكتشاف {anomaly_count} قيم غير طبيعية في "
                    f"فحوصات المريض"
                )
            
            # Add details about anomalous values
            if anomalous_labels:
                alert_message += ": "
                # Limit to first 3
                for i, label in enumerate(anomalous_labels[:3]):
                    if i > 0:
                        alert_message += ", "
                    # Shorten the label for display
                    display_label = label.replace('lab_', '').replace(
                        'vital_', ''
                    )
                    alert_message += display_label
                
                if len(anomalous_labels) > 3:
                    alert_message += f" و {len(anomalous_labels) - 3} أخرى"
            
            # Create alert data
            alert_data = {
                'alert_generated': True,
                'message': alert_message,
                'anomaly_count': anomaly_count,
                'anomalous_labels': anomalous_labels,
                'anomalous_values': anomaly_values,
                'normal_ranges': normal_ranges,
                'patient_id': detection_result.get('patient_id'),
                'timestamp': detection_result.get('timestamp')
            }
            
            # Log the alert
            audit_logger.log_user_action(
                user_id=user_id or 0,
                action="anomaly_alert",
                resource_type="patient_data",
                resource_id=detection_result.get('patient_id'),
                details={
                    'anomaly_count': anomaly_count,
                    'alert_message': alert_message
                }
            )
            
            logger.info(f"Anomaly alert generated: {alert_message}")
            return alert_data
            
        except Exception as e:
            logger.error(f"Error generating anomaly alert: {e}")
            return {
                'alert_generated': False,
                'error': str(e)
            }


# Global anomaly detection engine instance
anomaly_detector = AnomalyDetectionEngine()


def detect_patient_anomalies(
    patient_data: Dict[str, Any],
    method: str = 'statistical',
    user_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Detect anomalies in patient medical data
    
    Args:
        patient_data: Dictionary containing patient medical data
        method: Detection method to use
        user_id: ID of the user requesting detection
        
    Returns:
        Dictionary with anomaly detection results
    """
    return anomaly_detector.detect_medical_anomalies(
        patient_data, method, user_id
    )


def generate_anomaly_alert(
    detection_result: Dict[str, Any],
    user_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Generate alert for detected anomalies
    
    Args:
        detection_result: Results from anomaly detection
        user_id: ID of the user to notify
        
    Returns:
        Dictionary with alert information
    """
    return anomaly_detector.alert_on_anomalies(detection_result, user_id)