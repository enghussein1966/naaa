"""
AI Analysis Service for Medical AI System
"""
from typing import Dict, Any
import time
from ..tasks.ai_tasks import (
    predict_disease_probability,
    analyze_medical_image,
    analyze_time_series,
    detect_anomalies
)
from ..tasks.queue_manager import task_manager
from ..logging_config import logger, log_model_inference
from ..modules.registry import module_registry


class AIAnalysisService:
    """Service for handling AI analysis operations"""
    
    def __init__(self):
        """Initialize AI analysis service"""
        self.models = {}
        self.scaler = None
        self.module_registry = module_registry
        self._load_models()
    
    def _load_models(self):
        """Load AI models (placeholder implementation)"""
        # In a real implementation, this would load actual trained models
        logger.info("Loading AI models...")
        # For now, we'll just initialize empty models
        self.models = {
            'logistic': None,
            'random_forest': None,
            'svm': None,
            'knn': None,
            'naive_bayes': None,
            'decision_tree': None,
            'neural_network': None,
            'cnn': None,
            'lstm': None
        }
        logger.info("AI models loaded successfully")
    
    def analyze_basic_medical_data(
        self, 
        lab_data: Dict[str, float], 
        algorithm: str = 'ensemble',
        async_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Analyze basic medical data using AI models
        
        Args:
            lab_data: Dictionary of laboratory values
            algorithm: Algorithm to use for analysis
            async_mode: Whether to run asynchronously
            
        Returns:
            Analysis results
        """
        start_time = time.time()
        
        try:
            if async_mode:
                # Queue the task for background processing
                job_id = task_manager.enqueue_task(
                    predict_disease_probability,
                    self.models,
                    self.scaler,
                    lab_data,
                    algorithm
                )
                
                return {
                    'success': True,
                    'job_id': job_id,
                    'message': (
                        'Analysis queued for background '
                        'processing'
                    )
                }
            else:
                # Run synchronously
                result = predict_disease_probability(
                    self.models,
                    self.scaler,
                    lab_data,
                    algorithm
                )
                
                # Log the inference
                duration = time.time() - start_time
                log_model_inference(
                    algorithm,
                    lab_data,
                    result,
                    duration
                )
                
                return {
                    'success': True,
                    'analysis': result,
                    'duration': duration
                }
                
        except Exception as e:
            logger.error(f"Error in basic medical analysis: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def analyze_medical_image(
        self, 
        image_data: str,
        async_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Analyze medical image using CNN
        
        Args:
            image_data: Base64 encoded image data
            async_mode: Whether to run asynchronously
            
        Returns:
            Image analysis results
        """
        start_time = time.time()
        
        try:
            if async_mode:
                # Queue the task for background processing
                job_id = task_manager.enqueue_task(
                    analyze_medical_image,
                    self.models,
                    image_data
                )
                
                return {
                    'success': True,
                    'job_id': job_id,
                    'message': (
                        'Image analysis queued for '
                        'background processing'
                    )
                }
            else:
                # Run synchronously
                result = analyze_medical_image(
                    self.models,
                    image_data
                )
                
                # Log the inference
                duration = time.time() - start_time
                log_model_inference(
                    'cnn',
                    {'image_size': len(image_data)},
                    result,
                    duration
                )
                
                return {
                    'success': True,
                    'analysis': result,
                    'duration': duration
                }
                
        except Exception as e:
            logger.error(f"Error in medical image analysis: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def analyze_time_series_data(
        self, 
        time_data: list,
        async_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Analyze time series medical data using LSTM
        
        Args:
            time_data: List of time series values
            async_mode: Whether to run asynchronously
            
        Returns:
            Time series analysis results
        """
        start_time = time.time()
        
        try:
            if async_mode:
                # Queue the task for background processing
                job_id = task_manager.enqueue_task(
                    analyze_time_series,
                    self.models,
                    time_data
                )
                
                return {
                    'success': True,
                    'job_id': job_id,
                    'message': (
                        'Time series analysis queued for '
                        'background processing'
                    )
                }
            else:
                # Run synchronously
                result = analyze_time_series(
                    self.models,
                    time_data
                )
                
                # Log the inference
                duration = time.time() - start_time
                log_model_inference(
                    'lstm',
                    {'data_points': len(time_data)},
                    result,
                    duration
                )
                
                return {
                    'success': True,
                    'analysis': result,
                    'duration': duration
                }
                
        except Exception as e:
            logger.error(f"Error in time series analysis: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def detect_anomalies_in_data(
        self, 
        lab_values: list,
        async_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Detect anomalies in medical data
        
        Args:
            lab_values: List of laboratory values
            async_mode: Whether to run asynchronously
            
        Returns:
            Anomaly detection results
        """
        start_time = time.time()
        
        try:
            if async_mode:
                # Queue the task for background processing
                job_id = task_manager.enqueue_task(
                    detect_anomalies,
                    lab_values
                )
                
                return {
                    'success': True,
                    'job_id': job_id,
                    'message': (
                        'Anomaly detection queued for '
                        'background processing'
                    )
                }
            else:
                # Run synchronously
                result = detect_anomalies(lab_values)
                
                # Log the inference
                duration = time.time() - start_time
                log_model_inference(
                    'anomaly_detection',
                    {'values_count': len(lab_values)},
                    result,
                    duration
                )
                
                return {
                    'success': True,
                    'analysis': result,
                    'duration': duration
                }
                
        except Exception as e:
            logger.error(f"Error in anomaly detection: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def analyze_with_module(
        self,
        module_name: str,
        input_data: Any,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Analyze data using a registered module
        
        Args:
            module_name: Name of the module to use
            input_data: Input data for analysis
            **kwargs: Additional arguments for the analysis function
            
        Returns:
            Analysis results
        """
        return self.module_registry.analyze_with_module(
            module_name, input_data, **kwargs
        )
    
    def get_available_modules(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all available analysis modules
        
        Returns:
            Dictionary of available modules
        """
        return self.module_registry.get_all_modules()
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get the status of a background job
        
        Args:
            job_id: ID of the job to check
            
        Returns:
            Job status information
        """
        try:
            status = task_manager.get_job_status(job_id)
            return {
                'success': True,
                'job_id': job_id,
                'status': status
            }
        except Exception as e:
            logger.error(f"Error getting job status: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# Global AI analysis service instance
ai_service = AIAnalysisService()