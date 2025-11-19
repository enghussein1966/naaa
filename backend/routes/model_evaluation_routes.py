"""
Model Evaluation Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score
import numpy as np
from ..services.ai_analysis_service import ai_service


# Create router
router = APIRouter(prefix="/api/model-evaluation", tags=["Model Evaluation"])


# Pydantic models for request/response
class ModelEvaluationRequest(BaseModel):
    model_name: str
    true_labels: List[int]
    predicted_labels: List[int]
    predicted_probabilities: Optional[List[float]] = None


class ModelEvaluationResponse(BaseModel):
    success: bool
    model_name: str
    metrics: Dict[str, float]
    message: Optional[str] = None
    error: Optional[str] = None


class ModelMetricsHistoryResponse(BaseModel):
    success: bool
    model_name: str
    history: List[Dict[str, Any]]
    error: Optional[str] = None


class ModelComparisonRequest(BaseModel):
    model_names: List[str]
    true_labels: List[int]
    predicted_labels_dict: Dict[str, List[int]]
    predicted_probabilities_dict: Optional[Dict[str, List[float]]] = None


class ModelComparisonResponse(BaseModel):
    success: bool
    comparison: Dict[str, Dict[str, float]]
    best_model: Optional[str] = None
    error: Optional[str] = None


def require_model_evaluation_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require model evaluation permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.VIEW_ANALYSIS_RESULTS)
    pass


@router.post("/evaluate", response_model=ModelEvaluationResponse)
async def evaluate_model(
    request: ModelEvaluationRequest,
    user_id: int = Depends(require_model_evaluation_permission)
):
    """
    Evaluate a model using standard metrics
    """
    try:
        # Convert lists to numpy arrays
        y_true = np.array(request.true_labels)
        y_pred = np.array(request.predicted_labels)
        
        # Calculate metrics
        precision = precision_score(y_true, y_pred, average='weighted')
        recall = recall_score(y_true, y_pred, average='weighted')
        f1 = f1_score(y_true, y_pred, average='weighted')
        
        # Calculate ROC AUC if probabilities are provided
        roc_auc = None
        if request.predicted_probabilities:
            y_prob = np.array(request.predicted_probabilities)
            # For binary classification
            if len(np.unique(y_true)) == 2:
                roc_auc = roc_auc_score(y_true, y_prob)
            # For multiclass, we need to use one-vs-rest approach
            else:
                try:
                    roc_auc = roc_auc_score(y_true, y_prob, multi_class='ovr')
                except:
                    # If we can't calculate ROC AUC, set to None
                    roc_auc = None
        
        metrics = {
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'roc_auc': float(roc_auc) if roc_auc is not None else None
        }
        
        # Log the evaluation
        # In a real implementation, you would save these metrics to a database
        print(f"Model {request.model_name} evaluation: {metrics}")
        
        return ModelEvaluationResponse(
            success=True,
            model_name=request.model_name,
            metrics=metrics,
            message=f"Model {request.model_name} evaluated successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{model_name}", response_model=ModelMetricsHistoryResponse)
async def get_model_metrics_history(
    model_name: str,
    limit: int = 50
):
    """
    Get historical metrics for a model
    """
    try:
        # In a real implementation, you would fetch this from a database
        # For now, we'll return mock data
        history = [
            {
                'timestamp': '2025-06-01T10:00:00Z',
                'precision': 0.85,
                'recall': 0.82,
                'f1_score': 0.83,
                'roc_auc': 0.91
            },
            {
                'timestamp': '2025-06-02T10:00:00Z',
                'precision': 0.87,
                'recall': 0.84,
                'f1_score': 0.85,
                'roc_auc': 0.92
            },
            {
                'timestamp': '2025-06-03T10:00:00Z',
                'precision': 0.86,
                'recall': 0.83,
                'f1_score': 0.84,
                'roc_auc': 0.90
            }
        ]
        
        return ModelMetricsHistoryResponse(
            success=True,
            model_name=model_name,
            history=history
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare", response_model=ModelComparisonResponse)
async def compare_models(
    request: ModelComparisonRequest,
    user_id: int = Depends(require_model_evaluation_permission)
):
    """
    Compare multiple models
    """
    try:
        comparison = {}
        best_model = None
        best_f1 = -1
        
        # Evaluate each model
        for model_name in request.model_names:
            if model_name in request.predicted_labels_dict:
                y_true = np.array(request.true_labels)
                y_pred = np.array(request.predicted_labels_dict[model_name])
                
                # Calculate metrics
                precision = precision_score(y_true, y_pred, average='weighted')
                recall = recall_score(y_true, y_pred, average='weighted')
                f1 = f1_score(y_true, y_pred, average='weighted')
                
                # Calculate ROC AUC if probabilities are provided
                roc_auc = None
                if (request.predicted_probabilities_dict and 
                    model_name in request.predicted_probabilities_dict):
                    y_prob = np.array(request.predicted_probabilities_dict[model_name])
                    # For binary classification
                    if len(np.unique(y_true)) == 2:
                        roc_auc = roc_auc_score(y_true, y_prob)
                    # For multiclass, we need to use one-vs-rest approach
                    else:
                        try:
                            roc_auc = roc_auc_score(y_true, y_prob, multi_class='ovr')
                        except:
                            # If we can't calculate ROC AUC, set to None
                            roc_auc = None
                
                metrics = {
                    'precision': float(precision),
                    'recall': float(recall),
                    'f1_score': float(f1),
                    'roc_auc': float(roc_auc) if roc_auc is not None else None
                }
                
                comparison[model_name] = metrics
                
                # Track best model by F1 score
                if f1 > best_f1:
                    best_f1 = f1
                    best_model = model_name
        
        return ModelComparisonResponse(
            success=True,
            comparison=comparison,
            best_model=best_model,
            message="Model comparison completed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/available")
async def get_available_models():
    """
    Get list of available models for evaluation
    """
    try:
        # Get available modules from AI service
        modules = ai_service.get_available_modules()
        
        # Extract model names
        model_names = list(modules.keys())
        
        return {
            'success': True,
            'models': model_names,
            'message': 'Available models retrieved successfully'
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))