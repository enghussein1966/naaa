"""
Respiratory Device Routes for Medical AI System
Handles integration with respiratory medical devices and 
processing of respiratory data
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from datetime import datetime
import base64
from ..services.pft_service import pft_service
from ..services.abg_service import abg_service
from ..services.oximetry_service import oximetry_service
from ..services.imaging_service import imaging_service
from ..services.risk_prediction_service import risk_prediction_service


# Create router
router = APIRouter(
    prefix="/api/respiratory/devices", 
    tags=["Respiratory Devices"])


# Pydantic models for request/response
class RespiratoryDeviceDataRequest(BaseModel):
    device_id: str
    device_name: str
    data_type: str  # 'pft', 'abg', 'oximetry', 'imaging', 'risk_assessment'
    data: Dict[str, Any]
    timestamp: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


class RespiratoryDeviceDataResponse(BaseModel):
    success: bool
    device_id: str
    analysis_result: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    error: Optional[str] = None


class PFTDataRequest(BaseModel):
    fev1: float
    fvc: float
    fev1_fvc: float
    dlco: Optional[float] = None
    tlc: Optional[float] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    height: Optional[float] = None


class ABGDataRequest(BaseModel):
    ph: float
    paco2: float
    po2: float
    hco3: float
    na: Optional[float] = None
    cl: Optional[float] = None


class OximetryDataRequest(BaseModel):
    spo2_values: List[float]
    respiratory_rate: List[float]
    blood_pressure: List[List[float]]  # List of [systolic, diastolic] pairs
    timestamps: List[datetime]


class ImagingDataRequest(BaseModel):
    image_data: str  # Base64 encoded image
    image_type: str  # 'chest_xray' or 'ct_scan'
    clinical_notes: Optional[str] = None


class RiskAssessmentRequest(BaseModel):
    pft_data: Optional[Dict[str, Any]] = None
    abg_data: Optional[Dict[str, Any]] = None
    imaging_data: Optional[Dict[str, Any]] = None
    oximetry_data: Optional[Dict[str, Any]] = None
    clinical_history: Optional[Dict[str, Any]] = None


def require_respiratory_device_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require respiratory device permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(
    #     user_id, Permission.ACCESS_RESPIRATORY_DEVICES)
    pass


@router.post("/data", response_model=RespiratoryDeviceDataResponse)
async def process_respiratory_device_data(
    request: RespiratoryDeviceDataRequest,
    user_id: int = Depends(require_respiratory_device_permission)
):
    """
    Process data received from respiratory medical devices
    """
    try:
        # Process data based on type
        if request.data_type == "pft":
            # Process Pulmonary Function Test data
            pft_data = request.data
            result = pft_service.analyze_pft(
                fev1=pft_data.get("fev1", 0),
                fvc=pft_data.get("fvc", 0),
                fev1_fvc=pft_data.get("fev1_fvc", 0),
                dlco=pft_data.get("dlco"),
                tlc=pft_data.get("tlc"),
                age=pft_data.get("age"),
                sex=pft_data.get("sex"),
                height=pft_data.get("height")
            )
            
            return RespiratoryDeviceDataResponse(
                success=True,
                device_id=request.device_id,
                analysis_result=result,
                message="PFT data processed successfully"
            )
            
        elif request.data_type == "abg":
            # Process Arterial Blood Gas data
            abg_data = request.data
            result = abg_service.interpret_abg(
                ph=abg_data.get("ph", 7.4),
                paco2=abg_data.get("paco2", 40),
                po2=abg_data.get("po2", 80),
                hco3=abg_data.get("hco3", 24),
                na=abg_data.get("na"),
                cl=abg_data.get("cl")
            )
            
            return RespiratoryDeviceDataResponse(
                success=True,
                device_id=request.device_id,
                analysis_result=result,
                message="ABG data processed successfully"
            )
            
        elif request.data_type == "oximetry":
            # Process oximetry data
            oximetry_data = request.data
            # Convert blood pressure data to tuples
            bp_values = oximetry_data.get("blood_pressure", [])
            bp_data = [(bp[0], bp[1]) for bp in bp_values]
            
            result = oximetry_service.analyze_oximetry_data(
                spo2_values=oximetry_data.get("spo2_values", []),
                respiratory_rate=oximetry_data.get("respiratory_rate", []),
                blood_pressure=bp_data,
                timestamps=oximetry_data.get("timestamps", [])
            )
            
            return RespiratoryDeviceDataResponse(
                success=True,
                device_id=request.device_id,
                analysis_result=result,
                message="Oximetry data processed successfully"
            )
            
        elif request.data_type == "imaging":
            # Process imaging data
            imaging_data = request.data
            # Decode base64 image data
            image_bytes = base64.b64decode(imaging_data.get("image_data", ""))
            
            if imaging_data.get("image_type") == "chest_xray":
                result = imaging_service.analyze_chest_xray(
                    image_data=image_bytes,
                    clinical_notes=imaging_data.get("clinical_notes")
                )
            elif imaging_data.get("image_type") == "ct_scan":
                result = imaging_service.analyze_ct_scan(
                    image_data=image_bytes,
                    clinical_notes=imaging_data.get("clinical_notes")
                )
            else:
                raise ValueError("Unsupported imaging type")
            
            return RespiratoryDeviceDataResponse(
                success=True,
                device_id=request.device_id,
                analysis_result=result,
                message="Imaging data processed successfully"
            )
            
        elif request.data_type == "risk_assessment":
            # Process risk assessment data
            risk_data = request.data
            result = risk_prediction_service.predict_risk(
                pft_data=risk_data.get("pft_data"),
                abg_data=risk_data.get("abg_data"),
                imaging_data=risk_data.get("imaging_data"),
                oximetry_data=risk_data.get("oximetry_data"),
                clinical_history=risk_data.get("clinical_history")
            )
            
            return RespiratoryDeviceDataResponse(
                success=True,
                device_id=request.device_id,
                analysis_result=result,
                message="Risk assessment completed successfully"
            )
            
        else:
            raise ValueError(f"Unsupported data type: {request.data_type}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pft", response_model=RespiratoryDeviceDataResponse)
async def process_pft_data(
    request: PFTDataRequest,
    user_id: int = Depends(require_respiratory_device_permission)
):
    """
    Process Pulmonary Function Test data from respiratory devices
    """
    try:
        result = pft_service.analyze_pft(
            fev1=request.fev1,
            fvc=request.fvc,
            fev1_fvc=request.fev1_fvc,
            dlco=request.dlco,
            tlc=request.tlc,
            age=request.age,
            sex=request.sex,
            height=request.height
        )
        
        return RespiratoryDeviceDataResponse(
            success=True,
            device_id="pft_device",
            analysis_result=result,
            message="PFT data processed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/abg", response_model=RespiratoryDeviceDataResponse)
async def process_abg_data(
    request: ABGDataRequest,
    user_id: int = Depends(require_respiratory_device_permission)
):
    """
    Process Arterial Blood Gas data from respiratory devices
    """
    try:
        result = abg_service.interpret_abg(
            ph=request.ph,
            paco2=request.paco2,
            po2=request.po2,
            hco3=request.hco3,
            na=request.na,
            cl=request.cl
        )
        
        return RespiratoryDeviceDataResponse(
            success=True,
            device_id="abg_device",
            analysis_result=result,
            message="ABG data processed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/oximetry", response_model=RespiratoryDeviceDataResponse)
async def process_oximetry_data(
    request: OximetryDataRequest,
    user_id: int = Depends(require_respiratory_device_permission)
):
    """
    Process oximetry data from respiratory devices
    """
    try:
        # Convert blood pressure data to tuples
        bp_data = [(bp[0], bp[1]) for bp in request.blood_pressure]
        
        result = oximetry_service.analyze_oximetry_data(
            spo2_values=request.spo2_values,
            respiratory_rate=request.respiratory_rate,
            blood_pressure=bp_data,
            timestamps=request.timestamps
        )
        
        return RespiratoryDeviceDataResponse(
            success=True,
            device_id="oximetry_device",
            analysis_result=result,
            message="Oximetry data processed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/imaging", response_model=RespiratoryDeviceDataResponse)
async def process_imaging_data(
    request: ImagingDataRequest,
    user_id: int = Depends(require_respiratory_device_permission)
):
    """
    Process imaging data from respiratory devices
    """
    try:
        # Decode base64 image data
        image_bytes = base64.b64decode(request.image_data)
        
        if request.image_type == "chest_xray":
            result = imaging_service.analyze_chest_xray(
                image_data=image_bytes,
                clinical_notes=request.clinical_notes
            )
        elif request.image_type == "ct_scan":
            result = imaging_service.analyze_ct_scan(
                image_data=image_bytes,
                clinical_notes=request.clinical_notes
            )
        else:
            raise ValueError("Unsupported imaging type")
        
        return RespiratoryDeviceDataResponse(
            success=True,
            device_id="imaging_device",
            analysis_result=result,
            message="Imaging data processed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/risk-assessment", response_model=RespiratoryDeviceDataResponse)
async def process_risk_assessment(
    request: RiskAssessmentRequest,
    user_id: int = Depends(require_respiratory_device_permission)
):
    """
    Process risk assessment using multimodal respiratory data
    """
    try:
        result = risk_prediction_service.predict_risk(
            pft_data=request.pft_data,
            abg_data=request.abg_data,
            imaging_data=request.imaging_data,
            oximetry_data=request.oximetry_data,
            clinical_history=request.clinical_history
        )
        
        return RespiratoryDeviceDataResponse(
            success=True,
            device_id="risk_assessment_system",
            analysis_result=result,
            message="Risk assessment completed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))