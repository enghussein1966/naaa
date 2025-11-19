"""
Advanced AI Analysis Routes
FastAPI routes for all AI medical analysis models
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
import tempfile
import numpy as np

# Import AI models
from ai_models.medical_imaging import XRayAnalyzer, BrainTumorAnalyzer
from ai_models.lab_analysis import CBCAnalyzer
from ai_models.biosignals import ECGAnalyzer
from ai_models.nlp_medical import ComprehensiveMedicalTextAnalyzer

router = APIRouter(prefix="/api/ai-analysis", tags=["AI Analysis"])

# Initialize models (lazy loading in production)
xray_analyzer = None
brain_tumor_analyzer = None
cbc_analyzer = None
ecg_analyzer = None
text_analyzer = None


def get_xray_analyzer():
    """Get or initialize X-ray analyzer"""
    global xray_analyzer
    if xray_analyzer is None:
        xray_analyzer = XRayAnalyzer(model_type='resnet50')
    return xray_analyzer


def get_brain_tumor_analyzer():
    """Get or initialize brain tumor analyzer"""
    global brain_tumor_analyzer
    if brain_tumor_analyzer is None:
        brain_tumor_analyzer = BrainTumorAnalyzer()
    return brain_tumor_analyzer


def get_cbc_analyzer():
    """Get or initialize CBC analyzer"""
    global cbc_analyzer
    if cbc_analyzer is None:
        cbc_analyzer = CBCAnalyzer()
    return cbc_analyzer


def get_ecg_analyzer():
    """Get or initialize ECG analyzer"""
    global ecg_analyzer
    if ecg_analyzer is None:
        ecg_analyzer = ECGAnalyzer(sampling_rate=360)
    return ecg_analyzer


def get_text_analyzer():
    """Get or initialize text analyzer"""
    global text_analyzer
    if text_analyzer is None:
        text_analyzer = ComprehensiveMedicalTextAnalyzer()
    return text_analyzer


# Pydantic models for request/response
class CBCTestData(BaseModel):
    wbc: float
    rbc: float
    hemoglobin: float
    hematocrit: float
    mcv: float
    mch: float
    mchc: float
    platelets: float
    neutrophils: float
    lymphocytes: float
    monocytes: float
    eosinophils: float
    basophils: float
    rdw: Optional[float] = 13.0
    gender: str = 'male'
    age: Optional[int] = None


class MedicalTextData(BaseModel):
    text: str
    report_type: Optional[str] = 'clinical_note'


# X-ray Analysis Endpoint
@router.post("/xray/analyze")
async def analyze_xray(
    file: UploadFile = File(...),
    analyzer: XRayAnalyzer = Depends(get_xray_analyzer)
):
    """
    Analyze chest X-ray image for diseases
    
    Args:
        file: X-ray image file (JPEG, PNG)
        
    Returns:
        Diagnosis with confidence scores
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        # Analyze
        results = analyzer.predict(temp_path)
        
        # Clean up
        os.unlink(temp_path)
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'X-ray analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# Brain MRI Analysis Endpoint
@router.post("/mri/brain-tumor")
async def analyze_brain_mri(
    file: UploadFile = File(...),
    analyzer: BrainTumorAnalyzer = Depends(get_brain_tumor_analyzer)
):
    """
    Analyze brain MRI for tumor detection
    
    Args:
        file: Brain MRI image file
        
    Returns:
        Tumor segmentation and analysis
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        # Analyze
        results = analyzer.analyze_brain_mri(temp_path)
        
        # Clean up
        os.unlink(temp_path)
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Brain MRI analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# CBC Analysis Endpoint
@router.post("/lab/cbc")
async def analyze_cbc(
    cbc_data: CBCTestData,
    analyzer: CBCAnalyzer = Depends(get_cbc_analyzer)
):
    """
    Analyze Complete Blood Count (CBC) test results
    
    Args:
        cbc_data: CBC test values
        
    Returns:
        Diagnosis and recommendations
    """
    try:
        # Convert to dictionary
        data_dict = cbc_data.dict()
        gender = data_dict.pop('gender')
        age = data_dict.pop('age')
        
        # Analyze
        results = analyzer.analyze(data_dict, gender=gender, age=age)
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'CBC analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ECG Analysis Endpoint
@router.post("/biosignal/ecg")
async def analyze_ecg(
    file: UploadFile = File(...),
    analyzer: ECGAnalyzer = Depends(get_ecg_analyzer)
):
    """
    Analyze ECG signal for arrhythmias
    
    Args:
        file: ECG data file (CSV or NPY format)
        
    Returns:
        Arrhythmia detection results
    """
    try:
        # Read ECG data
        content = await file.read()
        
        # Parse based on file type
        if file.filename.endswith('.npy'):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.npy') as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name
            ecg_signal = np.load(temp_path)
            os.unlink(temp_path)
        elif file.filename.endswith('.csv'):
            # Parse CSV
            import io
            import pandas as pd
            df = pd.read_csv(io.BytesIO(content))
            ecg_signal = df.iloc[:, 0].values  # Assume first column is ECG
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use .npy or .csv")
        
        # Analyze
        results = analyzer.analyze(ecg_signal)
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'ECG analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# Medical Text Analysis Endpoint
@router.post("/nlp/analyze-report")
async def analyze_medical_text(
    text_data: MedicalTextData,
    analyzer: ComprehensiveMedicalTextAnalyzer = Depends(get_text_analyzer)
):
    """
    Analyze medical text (reports, clinical notes)
    
    Args:
        text_data: Medical text content
        
    Returns:
        Extracted entities, diagnosis, summary
    """
    try:
        # Analyze
        results = analyzer.analyze(text_data.text)
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Medical text analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# Batch Analysis Endpoint
@router.post("/batch/xray")
async def batch_analyze_xrays(
    files: List[UploadFile] = File(...),
    analyzer: XRayAnalyzer = Depends(get_xray_analyzer)
):
    """
    Batch analyze multiple X-ray images
    
    Args:
        files: List of X-ray image files
        
    Returns:
        Analysis results for all images
    """
    try:
        results = []
        
        for file in files:
            # Save temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_path = temp_file.name
            
            # Analyze
            analysis = analyzer.predict(temp_path)
            
            results.append({
                'filename': file.filename,
                'analysis': analysis
            })
            
            # Clean up
            os.unlink(temp_path)
        
        return JSONResponse(content={
            'success': True,
            'results': results,
            'total_analyzed': len(results),
            'message': 'Batch analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch analysis failed: {str(e)}")


# Model Information Endpoint
@router.get("/models/info")
async def get_models_info():
    """
    Get information about available AI models
    
    Returns:
        List of available models and their capabilities
    """
    models_info = {
        'medical_imaging': {
            'xray_analysis': {
                'name': 'Chest X-ray Analyzer',
                'model_type': 'ResNet50 CNN',
                'capabilities': [
                    'Pneumonia detection (bacterial/viral)',
                    'Lung cancer detection',
                    'Tuberculosis detection',
                    'COVID-19 detection'
                ],
                'input_format': 'JPEG/PNG image',
                'endpoint': '/api/ai-analysis/xray/analyze'
            },
            'brain_tumor_analysis': {
                'name': 'Brain Tumor Analyzer',
                'model_type': 'U-Net Segmentation',
                'capabilities': [
                    'Tumor detection',
                    'Tumor segmentation',
                    'Volume calculation',
                    'Severity assessment'
                ],
                'input_format': 'JPEG/PNG MRI image',
                'endpoint': '/api/ai-analysis/mri/brain-tumor'
            }
        },
        'laboratory_tests': {
            'cbc_analysis': {
                'name': 'CBC Analyzer',
                'model_type': 'Gradient Boosting + Rule-based',
                'capabilities': [
                    'Anemia detection',
                    'Infection detection',
                    'Blood disorder identification',
                    'Abnormality detection'
                ],
                'input_format': 'JSON with CBC values',
                'endpoint': '/api/ai-analysis/lab/cbc'
            }
        },
        'biosignals': {
            'ecg_analysis': {
                'name': 'ECG Analyzer',
                'model_type': '1D-CNN + LSTM',
                'capabilities': [
                    'Arrhythmia detection',
                    'Heart rate variability analysis',
                    'Atrial fibrillation detection',
                    'Emergency condition detection'
                ],
                'input_format': 'CSV or NPY file',
                'endpoint': '/api/ai-analysis/biosignal/ecg'
            }
        },
        'nlp': {
            'medical_text_analysis': {
                'name': 'Medical Text Analyzer',
                'model_type': 'BioBERT + NER',
                'capabilities': [
                    'Entity extraction (diseases, drugs, symptoms)',
                    'Diagnosis extraction',
                    'Treatment plan extraction',
                    'Report summarization',
                    'Specialty classification'
                ],
                'input_format': 'Plain text',
                'endpoint': '/api/ai-analysis/nlp/analyze-report'
            }
        }
    }
    
    return JSONResponse(content={
        'success': True,
        'models': models_info,
        'total_models': sum(len(category) for category in models_info.values())
    })
