"""
Medical Records Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from datetime import date
from ..services.medical_records_service import medical_records_service


# Create router
router = APIRouter(prefix="/api/records", tags=["Medical Records"])


# Pydantic models for request/response
class PatientCreateRequest(BaseModel):
    full_name: str
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None


class MedicalTestCreateRequest(BaseModel):
    test_type: str
    status: Optional[str] = "Pending"


class DiagnosticResultCreateRequest(BaseModel):
    result_summary: str
    confidence_score: Optional[float] = None
    ai_model_version: Optional[str] = None


class PatientRecordResponse(BaseModel):
    success: bool
    patient_id: Optional[int] = None
    message: Optional[str] = None
    error: Optional[str] = None


class TestRecordResponse(BaseModel):
    success: bool
    test_id: Optional[int] = None
    message: Optional[str] = None
    error: Optional[str] = None


class ResultRecordResponse(BaseModel):
    success: bool
    result_id: Optional[int] = None
    message: Optional[str] = None
    error: Optional[str] = None


class PatientDataResponse(BaseModel):
    success: bool
    patient: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class SearchResponse(BaseModel):
    success: bool
    tests: Optional[List[Dict[str, Any]]] = None
    count: Optional[int] = None
    error: Optional[str] = None


def get_current_user(user_id: int = 1):  # Placeholder
    """
    Dependency to get current user
    In a real implementation, this would extract user from token
    """
    return user_id


@router.post("/patients", response_model=PatientRecordResponse)
async def create_patient(
    request: PatientCreateRequest,
    user_id: int = Depends(get_current_user)
):
    """
    Create a new patient record
    """
    try:
        result = medical_records_service.create_patient_record(
            user_id=user_id,
            patient_data=request.dict()
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return PatientRecordResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tests/{patient_id}", response_model=TestRecordResponse)
async def create_medical_test(
    patient_id: int,
    request: MedicalTestCreateRequest,
    user_id: int = Depends(get_current_user)
):
    """
    Create a new medical test for a patient
    """
    try:
        result = medical_records_service.create_medical_test(
            user_id=user_id,
            patient_id=patient_id,
            test_data=request.dict()
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return TestRecordResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/results/{test_id}", response_model=ResultRecordResponse)
async def add_diagnostic_result(
    test_id: int,
    request: DiagnosticResultCreateRequest,
    user_id: int = Depends(get_current_user)
):
    """
    Add diagnostic result to a medical test
    """
    try:
        result = medical_records_service.add_diagnostic_result(
            user_id=user_id,
            test_id=test_id,
            result_data=request.dict()
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return ResultRecordResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patients/{patient_id}", response_model=PatientDataResponse)
async def get_patient_records(
    patient_id: int,
    user_id: int = Depends(get_current_user)
):
    """
    Get patient records
    """
    try:
        result = medical_records_service.get_patient_records(
            user_id=user_id,
            patient_id=patient_id
        )
        
        if not result['success']:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return PatientDataResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search", response_model=SearchResponse)
async def search_medical_tests(
    test_type: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    user_id: int = Depends(get_current_user)
):
    """
    Search medical tests based on criteria
    """
    try:
        # Build search criteria
        search_criteria = {}
        if test_type:
            search_criteria['test_type'] = test_type
        if status:
            search_criteria['status'] = status
        if date_from:
            search_criteria['date_from'] = date_from
        if date_to:
            search_criteria['date_to'] = date_to
        
        result = medical_records_service.search_medical_tests(
            user_id=user_id,
            search_criteria=search_criteria
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return SearchResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))