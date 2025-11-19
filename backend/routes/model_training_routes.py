# Standard library imports
import sys
import os
import logging
from typing import Dict, Any

# Third-party imports
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

# Add the parent directory to the path to import from model_training
parent_dir = os.path.join(os.path.dirname(__file__), '..')
sys.path.append(parent_dir)

# Local imports
from model_training.orchestrator import (
    ModelTrainingOrchestrator, 
    TrainingConfig
)
from model_training.serving import ModelServingEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/model-training", tags=["model-training"])

# Initialize orchestrator and serving engine
orchestrator = ModelTrainingOrchestrator()
serving_engine = ModelServingEngine()


class TrainingRequest(BaseModel):
    model_name: str
    modality: str
    department: str
    site: str
    hyperparameters: Dict[str, Any] = {}
    preprocessing_recipe: str = "standard_preprocessing"
    force_retrain: bool = False


class PredictionRequest(BaseModel):
    model_name: str
    input_data: Dict[str, Any]


class PromotionRequest(BaseModel):
    model_name: str
    version: str


class ModelInfo(BaseModel):
    model_name: str
    version: str
    metrics: Dict[str, float]
    status: str
    created_at: str
    dataset_size: int
    training_duration: float


@router.post("/trigger-training")
async def trigger_training(
    request: TrainingRequest, 
    background_tasks: BackgroundTasks
):
    """
    Trigger automated model training based on new data detection
    """
    try:
        # Check if there's new data that warrants retraining
        if not request.force_retrain and not orchestrator.detect_new_data(
            request.modality, request.department, request.site
        ):
            return {
                "status": "skipped",
                "message": "No significant new data detected for retraining"
            }
        
        # Validate data integrity
        # In a real implementation, this would check actual data sources
        data_source = f"database:{request.modality}"
        if not orchestrator.validate_data_integrity(data_source):
            raise HTTPException(
                status_code=400, 
                detail="Data integrity validation failed"
            )
        
        # Create dataset snapshot
        snapshot_id = orchestrator.create_dataset_snapshot(data_source)
        
        # Create training configuration
        config = TrainingConfig(
            model_name=request.model_name,
            modality=request.modality,
            department=request.department,
            site=request.site,
            hyperparameters=request.hyperparameters,
            preprocessing_recipe=request.preprocessing_recipe
        )
        
        # Kick off training in background
        job_id = orchestrator.kickoff_training(config, snapshot_id)
        
        return {
            "status": "started",
            "job_id": job_id,
            "message": f"Training job started for model {request.model_name}",
            "snapshot_id": snapshot_id
        }
        
    except Exception as e:
        logger.error(f"Error triggering training: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to trigger training: {str(e)}"
        )


@router.post("/predict")
async def serve_prediction(request: PredictionRequest):
    """
    Serve a prediction using the active model
    """
    try:
        result = serving_engine.serve_prediction(
            request.model_name, 
            request.input_data
        )
        
        if result["status"] == "error":
            raise HTTPException(
                status_code=400, 
                detail=result["error"]
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Error serving prediction: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to serve prediction: {str(e)}"
        )


@router.post("/promote-model")
async def promote_model(request: PromotionRequest):
    """
    Promote a candidate model to active status
    """
    try:
        success = orchestrator.promote_model(
            request.model_name, 
            request.version
        )
        
        if not success:
            raise HTTPException(
                status_code=400, 
                detail=(
                    f"Failed to promote model {request.model_name} "
                    f"version {request.version}"
                )
            )
        
        return {
            "status": "success",
            "message": (
                f"Model {request.model_name} version {request.version} "
                f"promoted to active"
            )
        }
        
    except Exception as e:
        logger.error(f"Error promoting model: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to promote model: {str(e)}"
        )


@router.post("/rollback-model/{model_name}")
async def rollback_model(model_name: str):
    """
    Rollback to the previous active model version
    """
    try:
        success = orchestrator.rollback_model(model_name)
        
        if not success:
            raise HTTPException(
                status_code=400, 
                detail=f"Failed to rollback model {model_name}"
            )
        
        return {
            "status": "success",
            "message": f"Model {model_name} rolled back to previous version"
        }
        
    except Exception as e:
        logger.error(f"Error rolling back model: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to rollback model: {str(e)}"
        )


@router.get("/active-model/{model_name}")
async def get_active_model(model_name: str):
    """
    Get information about the currently active model
    """
    try:
        model_info = orchestrator.get_active_model(model_name)
        
        if model_info is None:
            raise HTTPException(
                status_code=404, 
                detail=f"No active model found for {model_name}"
            )
        
        return model_info
        
    except Exception as e:
        logger.error(f"Error getting active model: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to get active model: {str(e)}"
        )


@router.get("/model-history/{model_name}")
async def get_model_history(model_name: str):
    """
    Get the training history for a model
    """
    try:
        history = orchestrator.get_model_history(model_name)
        return history
        
    except Exception as e:
        logger.error(f"Error getting model history: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to get model history: {str(e)}"
        )


@router.get("/cache-stats")
async def get_cache_stats():
    """
    Get model cache statistics
    """
    try:
        stats = serving_engine.get_cache_stats()
        return stats
        
    except Exception as e:
        logger.error(f"Error getting cache stats: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to get cache stats: {str(e)}"
        )


@router.post("/warm-up-cache")
async def warm_up_cache():
    """
    Pre-load active models into cache
    """
    try:
        serving_engine.warm_up_cache()
        return {
            "status": "success",
            "message": "Cache warm-up completed"
        }
        
    except Exception as e:
        logger.error(f"Error warming up cache: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to warm up cache: {str(e)}"
        )