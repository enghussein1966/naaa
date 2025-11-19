"""
AI Analysis Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from ..services.ai_analysis_service import ai_service


# Create router
router = APIRouter(prefix="/api/analyze", tags=["AI Analysis"])


# Pydantic models for request/response
class BasicAnalysisRequest(BaseModel):
    lab_values: Dict[str, float]
    algorithm: Optional[str] = "ensemble"
    async_mode: Optional[bool] = False


class ImageAnalysisRequest(BaseModel):
    image: str  # Base64 encoded image
    async_mode: Optional[bool] = False


class TimeSeriesRequest(BaseModel):
    time_values: list
    async_mode: Optional[bool] = False


class AnomalyDetectionRequest(BaseModel):
    values: list
    async_mode: Optional[bool] = False


class ModuleAnalysisRequest(BaseModel):
    module_name: str
    input_data: Dict[str, Any]
    additional_params: Optional[Dict[str, Any]] = None


class AvailableModulesResponse(BaseModel):
    success: bool
    modules: Dict[str, Dict[str, Any]]
    error: Optional[str] = None


class AnalysisResponse(BaseModel):
    success: bool
    analysis: Optional[Dict[str, Any]] = None
    job_id: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None
    duration: Optional[float] = None


class JobStatusResponse(BaseModel):
    success: bool
    job_id: str
    status: Dict[str, Any]
    error: Optional[str] = None


def require_analysis_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require analysis permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.RUN_BASIC_ANALYSIS)
    pass


@router.post("/basic", response_model=AnalysisResponse)
async def analyze_basic(
    request: BasicAnalysisRequest,
    user_id: int = Depends(require_analysis_permission)
):
    """
    Analyze basic medical data using AI models
    """
    try:
        # Use default algorithm if none provided
        algorithm = request.algorithm or "ensemble"
        
        result = ai_service.analyze_basic_medical_data(
            lab_data=request.lab_values,
            algorithm=algorithm,
            async_mode=request.async_mode or False
        )
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return AnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/image", response_model=AnalysisResponse)
async def analyze_image(
    request: ImageAnalysisRequest,
    user_id: int = Depends(require_analysis_permission)
):
    """
    Analyze medical image using CNN
    """
    try:
        result = ai_service.analyze_medical_image(
            image_data=request.image,
            async_mode=request.async_mode or False
        )
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return AnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/timeseries", response_model=AnalysisResponse)
async def analyze_timeseries(
    request: TimeSeriesRequest,
    user_id: int = Depends(require_analysis_permission)
):
    """
    Analyze time series medical data using LSTM
    """
    try:
        result = ai_service.analyze_time_series_data(
            time_data=request.time_values,
            async_mode=request.async_mode or False
        )
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return AnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/anomaly", response_model=AnalysisResponse)
async def detect_anomalies(
    request: AnomalyDetectionRequest,
    user_id: int = Depends(require_analysis_permission)
):
    """
    Detect anomalies in medical data
    """
    try:
        result = ai_service.detect_anomalies_in_data(
            lab_values=request.values,
            async_mode=request.async_mode or False
        )
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return AnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/job/{job_id}", response_model=JobStatusResponse)
async def get_analysis_job_status(job_id: str):
    """
    Get the status of an analysis job
    """
    try:
        result = ai_service.get_job_status(job_id)
        
        if not result['success']:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return JobStatusResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/module", response_model=AnalysisResponse)
async def analyze_with_module(request: ModuleAnalysisRequest):
    """
    Analyze data using a registered module
    """
    try:
        # Prepare additional parameters
        additional_params = request.additional_params or {}
        
        result = ai_service.analyze_with_module(
            module_name=request.module_name,
            input_data=request.input_data,
            **additional_params
        )
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return AnalysisResponse(
            success=True,
            analysis=result['result'],
            message=f"Analysis completed with module: {request.module_name}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/modules", response_model=AvailableModulesResponse)
async def get_available_modules():
    """
    Get all available analysis modules
    """
    try:
        modules = ai_service.get_available_modules()
        
        return AvailableModulesResponse(
            success=True,
            modules=modules
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))