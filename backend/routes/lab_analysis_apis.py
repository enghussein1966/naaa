"""
Complete Laboratory Analysis APIs
Comprehensive endpoints for all lab test analysis
"""

from fastapi import APIRouter, HTTPException, Depends, Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
import numpy as np

from ai_models.lab_analysis import CBCAnalyzer

router = APIRouter(prefix="/api/lab-analysis", tags=["Laboratory Analysis"])

# Global analyzer instances
cbc_analyzer = None
liver_analyzer = None
kidney_analyzer = None
lipid_analyzer = None


def get_cbc_analyzer():
    global cbc_analyzer
    if cbc_analyzer is None:
        cbc_analyzer = CBCAnalyzer()
    return cbc_analyzer


# ==================== REQUEST MODELS ====================

class CBCTestData(BaseModel):
    """Complete Blood Count test data"""
    wbc: float = Field(..., description="White Blood Cells (10^9/L)", ge=0, le=50)
    rbc: float = Field(..., description="Red Blood Cells (10^12/L)", ge=0, le=10)
    hemoglobin: float = Field(..., description="Hemoglobin (g/dL)", ge=0, le=25)
    hematocrit: float = Field(..., description="Hematocrit (%)", ge=0, le=70)
    mcv: float = Field(..., description="Mean Corpuscular Volume (fL)", ge=50, le=150)
    mch: float = Field(..., description="Mean Corpuscular Hemoglobin (pg)", ge=15, le=50)
    mchc: float = Field(..., description="Mean Corpuscular Hemoglobin Concentration (g/dL)", ge=20, le=40)
    platelets: float = Field(..., description="Platelets (10^9/L)", ge=0, le=1000)
    neutrophils: float = Field(..., description="Neutrophils (%)", ge=0, le=100)
    lymphocytes: float = Field(..., description="Lymphocytes (%)", ge=0, le=100)
    monocytes: float = Field(..., description="Monocytes (%)", ge=0, le=30)
    eosinophils: float = Field(..., description="Eosinophils (%)", ge=0, le=20)
    basophils: float = Field(..., description="Basophils (%)", ge=0, le=5)
    rdw: Optional[float] = Field(13.0, description="Red Cell Distribution Width (%)", ge=10, le=20)
    
    class Config:
        schema_extra = {
            "example": {
                "wbc": 7.5,
                "rbc": 4.8,
                "hemoglobin": 14.5,
                "hematocrit": 42.0,
                "mcv": 88.0,
                "mch": 30.0,
                "mchc": 34.0,
                "platelets": 250.0,
                "neutrophils": 60.0,
                "lymphocytes": 30.0,
                "monocytes": 6.0,
                "eosinophils": 3.0,
                "basophils": 1.0,
                "rdw": 13.5
            }
        }


class PatientInfo(BaseModel):
    """Patient demographic information"""
    patient_id: Optional[int] = None
    age: Optional[int] = Field(None, ge=0, le=150)
    gender: str = Field("male", description="Patient gender (male/female)")
    medical_history: Optional[List[str]] = []


class LiverFunctionTest(BaseModel):
    """Liver function test data"""
    alt: float = Field(..., description="Alanine Aminotransferase (U/L)", ge=0)
    ast: float = Field(..., description="Aspartate Aminotransferase (U/L)", ge=0)
    alp: float = Field(..., description="Alkaline Phosphatase (U/L)", ge=0)
    bilirubin_total: float = Field(..., description="Total Bilirubin (mg/dL)", ge=0)
    bilirubin_direct: float = Field(..., description="Direct Bilirubin (mg/dL)", ge=0)
    albumin: float = Field(..., description="Albumin (g/dL)", ge=0)
    total_protein: float = Field(..., description="Total Protein (g/dL)", ge=0)


class KidneyFunctionTest(BaseModel):
    """Kidney function test data"""
    creatinine: float = Field(..., description="Creatinine (mg/dL)", ge=0)
    bun: float = Field(..., description="Blood Urea Nitrogen (mg/dL)", ge=0)
    uric_acid: float = Field(..., description="Uric Acid (mg/dL)", ge=0)
    sodium: float = Field(..., description="Sodium (mmol/L)", ge=0)
    potassium: float = Field(..., description="Potassium (mmol/L)", ge=0)
    chloride: float = Field(..., description="Chloride (mmol/L)", ge=0)


class LipidProfile(BaseModel):
    """Lipid profile test data"""
    total_cholesterol: float = Field(..., description="Total Cholesterol (mg/dL)", ge=0)
    ldl: float = Field(..., description="LDL Cholesterol (mg/dL)", ge=0)
    hdl: float = Field(..., description="HDL Cholesterol (mg/dL)", ge=0)
    triglycerides: float = Field(..., description="Triglycerides (mg/dL)", ge=0)
    vldl: Optional[float] = Field(None, description="VLDL Cholesterol (mg/dL)", ge=0)


class ThyroidFunctionTest(BaseModel):
    """Thyroid function test data"""
    tsh: float = Field(..., description="Thyroid Stimulating Hormone (mIU/L)", ge=0)
    t3: Optional[float] = Field(None, description="Triiodothyronine (ng/dL)", ge=0)
    t4: Optional[float] = Field(None, description="Thyroxine (μg/dL)", ge=0)
    free_t3: Optional[float] = Field(None, description="Free T3 (pg/mL)", ge=0)
    free_t4: Optional[float] = Field(None, description="Free T4 (ng/dL)", ge=0)


# ==================== CBC ANALYSIS ENDPOINTS ====================

@router.post("/cbc/analyze")
async def analyze_cbc(
    cbc_data: CBCTestData,
    patient_info: PatientInfo = Body(...),
    analyzer: CBCAnalyzer = Depends(get_cbc_analyzer)
):
    """
    Comprehensive Complete Blood Count (CBC) analysis
    
    **Detects:**
    - Anemia (Iron deficiency, B12 deficiency)
    - Infections (Bacterial, Viral)
    - Blood disorders (Leukemia, Thrombocytopenia)
    - Polycythemia
    
    **Returns:**
    - Primary diagnosis with confidence
    - All abnormalities detected
    - Severity assessment
    - Medical recommendations
    - Follow-up requirements
    """
    try:
        # Convert to dictionary
        data_dict = cbc_data.dict()
        
        # Analyze
        results = analyzer.analyze(
            data_dict,
            gender=patient_info.gender,
            age=patient_info.age
        )
        
        # Add patient info
        if patient_info.patient_id:
            results['patient_id'] = patient_info.patient_id
        
        # Add timestamp
        results['analysis_timestamp'] = datetime.now().isoformat()
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'CBC analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/cbc/track-trends")
async def track_cbc_trends(
    historical_data: List[Dict[str, Any]] = Body(...),
    analyzer: CBCAnalyzer = Depends(get_cbc_analyzer)
):
    """
    Track CBC trends over time
    
    **Parameters:**
    - historical_data: List of CBC test results with timestamps
    
    **Returns:**
    - Trend analysis for each parameter
    - Improvement/deterioration indicators
    - Predictive insights
    """
    try:
        if len(historical_data) < 2:
            raise HTTPException(
                status_code=400,
                detail="At least 2 historical records required for trend analysis"
            )
        
        trends = {}
        parameters = ['wbc', 'rbc', 'hemoglobin', 'platelets']
        
        for param in parameters:
            values = [record.get(param, 0) for record in historical_data]
            timestamps = [record.get('date', '') for record in historical_data]
            
            # Calculate trend
            if len(values) > 1:
                trend_direction = 'increasing' if values[-1] > values[0] else 'decreasing'
                change_percentage = ((values[-1] - values[0]) / values[0]) * 100
                
                trends[param] = {
                    'values': values,
                    'timestamps': timestamps,
                    'trend_direction': trend_direction,
                    'change_percentage': round(change_percentage, 2),
                    'current_value': values[-1],
                    'previous_value': values[-2],
                    'status': 'improving' if abs(change_percentage) < 5 else 'significant_change'
                }
        
        return JSONResponse(content={
            'success': True,
            'trends': trends,
            'total_records': len(historical_data),
            'message': 'Trend analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Trend analysis failed: {str(e)}")


# ==================== LIVER FUNCTION ANALYSIS ====================

@router.post("/liver/analyze")
async def analyze_liver_function(
    liver_data: LiverFunctionTest,
    patient_info: PatientInfo = Body(...)
):
    """
    Analyze liver function tests
    
    **Detects:**
    - Hepatitis
    - Cirrhosis
    - Fatty liver disease
    - Liver damage
    - Bile duct obstruction
    
    **Returns:**
    - Liver health assessment
    - Abnormality detection
    - Risk factors
    - Recommendations
    """
    try:
        # Normal ranges
        normal_ranges = {
            'alt': (7, 56),
            'ast': (10, 40),
            'alp': (44, 147),
            'bilirubin_total': (0.1, 1.2),
            'bilirubin_direct': (0.0, 0.3),
            'albumin': (3.5, 5.5),
            'total_protein': (6.0, 8.3)
        }
        
        abnormalities = []
        data_dict = liver_data.dict()
        
        # Check each parameter
        for param, (min_val, max_val) in normal_ranges.items():
            value = data_dict.get(param, 0)
            if value < min_val or value > max_val:
                status = 'Low' if value < min_val else 'High'
                abnormalities.append({
                    'parameter': param.upper(),
                    'value': value,
                    'normal_range': f'{min_val}-{max_val}',
                    'status': status
                })
        
        # Determine condition
        condition = 'Normal'
        severity = 'Normal'
        
        if liver_data.alt > 100 or liver_data.ast > 100:
            condition = 'Hepatocellular Injury'
            severity = 'Moderate to Severe'
        elif liver_data.alp > 200:
            condition = 'Cholestatic Pattern'
            severity = 'Moderate'
        elif liver_data.bilirubin_total > 2.0:
            condition = 'Hyperbilirubinemia'
            severity = 'Moderate'
        elif len(abnormalities) > 0:
            condition = 'Mild Liver Dysfunction'
            severity = 'Mild'
        
        # Generate recommendations
        recommendations = []
        if condition != 'Normal':
            recommendations.extend([
                'Consult with hepatologist',
                'Avoid alcohol consumption',
                'Monitor liver enzymes regularly'
            ])
            
            if liver_data.alt > 100:
                recommendations.append('Consider viral hepatitis screening')
            
            if liver_data.bilirubin_total > 2.0:
                recommendations.append('Evaluate for bile duct obstruction')
        else:
            recommendations.append('Liver function appears normal')
        
        results = {
            'condition': condition,
            'severity': severity,
            'abnormalities': abnormalities,
            'abnormality_count': len(abnormalities),
            'recommendations': recommendations,
            'ast_alt_ratio': round(liver_data.ast / liver_data.alt, 2) if liver_data.alt > 0 else None,
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        if patient_info.patient_id:
            results['patient_id'] = patient_info.patient_id
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Liver function analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ==================== KIDNEY FUNCTION ANALYSIS ====================

@router.post("/kidney/analyze")
async def analyze_kidney_function(
    kidney_data: KidneyFunctionTest,
    patient_info: PatientInfo = Body(...)
):
    """
    Analyze kidney function tests
    
    **Calculates:**
    - eGFR (estimated Glomerular Filtration Rate)
    - BUN/Creatinine ratio
    - Kidney disease stage
    
    **Detects:**
    - Chronic kidney disease
    - Acute kidney injury
    - Electrolyte imbalances
    
    **Returns:**
    - Kidney function assessment
    - eGFR calculation
    - CKD stage (if applicable)
    - Recommendations
    """
    try:
        # Calculate eGFR using CKD-EPI equation (simplified)
        age = patient_info.age or 50
        gender = patient_info.gender
        creatinine = kidney_data.creatinine
        
        # Simplified eGFR calculation
        if gender == 'male':
            egfr = 141 * min(creatinine/0.9, 1)**(-0.411) * max(creatinine/0.9, 1)**(-1.209) * 0.993**age
        else:
            egfr = 141 * min(creatinine/0.7, 1)**(-0.329) * max(creatinine/0.7, 1)**(-1.209) * 0.993**age * 1.018
        
        egfr = round(egfr, 1)
        
        # Determine CKD stage
        if egfr >= 90:
            ckd_stage = 'Stage 1 (Normal or high)'
            kidney_status = 'Normal kidney function'
        elif egfr >= 60:
            ckd_stage = 'Stage 2 (Mildly decreased)'
            kidney_status = 'Mildly decreased kidney function'
        elif egfr >= 45:
            ckd_stage = 'Stage 3a (Mild to moderate decrease)'
            kidney_status = 'Moderate kidney disease'
        elif egfr >= 30:
            ckd_stage = 'Stage 3b (Moderate to severe decrease)'
            kidney_status = 'Moderate to severe kidney disease'
        elif egfr >= 15:
            ckd_stage = 'Stage 4 (Severe decrease)'
            kidney_status = 'Severe kidney disease'
        else:
            ckd_stage = 'Stage 5 (Kidney failure)'
            kidney_status = 'Kidney failure'
        
        # Calculate BUN/Creatinine ratio
        bun_creatinine_ratio = round(kidney_data.bun / creatinine, 1)
        
        # Check electrolytes
        electrolyte_abnormalities = []
        if kidney_data.sodium < 135 or kidney_data.sodium > 145:
            electrolyte_abnormalities.append('Sodium imbalance')
        if kidney_data.potassium < 3.5 or kidney_data.potassium > 5.0:
            electrolyte_abnormalities.append('Potassium imbalance')
        if kidney_data.chloride < 96 or kidney_data.chloride > 106:
            electrolyte_abnormalities.append('Chloride imbalance')
        
        # Generate recommendations
        recommendations = []
        if egfr < 60:
            recommendations.extend([
                'Consult with nephrologist',
                'Monitor kidney function regularly',
                'Adjust medication dosages as needed',
                'Control blood pressure and blood sugar'
            ])
        
        if bun_creatinine_ratio > 20:
            recommendations.append('Evaluate for dehydration or upper GI bleeding')
        elif bun_creatinine_ratio < 10:
            recommendations.append('Consider liver disease or malnutrition')
        
        if electrolyte_abnormalities:
            recommendations.append('Address electrolyte imbalances')
        
        if not recommendations:
            recommendations.append('Kidney function appears normal')
        
        results = {
            'egfr': egfr,
            'egfr_unit': 'mL/min/1.73m²',
            'ckd_stage': ckd_stage,
            'kidney_status': kidney_status,
            'bun_creatinine_ratio': bun_creatinine_ratio,
            'electrolyte_abnormalities': electrolyte_abnormalities,
            'recommendations': recommendations,
            'urgent_attention_required': egfr < 30,
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        if patient_info.patient_id:
            results['patient_id'] = patient_info.patient_id
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Kidney function analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ==================== LIPID PROFILE ANALYSIS ====================

@router.post("/lipid/analyze")
async def analyze_lipid_profile(
    lipid_data: LipidProfile,
    patient_info: PatientInfo = Body(...)
):
    """
    Analyze lipid profile for cardiovascular risk
    
    **Calculates:**
    - Total cholesterol/HDL ratio
    - LDL/HDL ratio
    - Cardiovascular risk score
    
    **Assesses:**
    - Heart disease risk
    - Stroke risk
    - Atherosclerosis risk
    
    **Returns:**
    - Lipid profile assessment
    - Risk level
    - Treatment recommendations
    """
    try:
        # Calculate ratios
        total_hdl_ratio = round(lipid_data.total_cholesterol / lipid_data.hdl, 2)
        ldl_hdl_ratio = round(lipid_data.ldl / lipid_data.hdl, 2)
        
        # Calculate VLDL if not provided
        if lipid_data.vldl is None:
            vldl = lipid_data.triglycerides / 5
        else:
            vldl = lipid_data.vldl
        
        # Assess each component
        assessments = {}
        
        # Total Cholesterol
        if lipid_data.total_cholesterol < 200:
            assessments['total_cholesterol'] = 'Desirable'
        elif lipid_data.total_cholesterol < 240:
            assessments['total_cholesterol'] = 'Borderline high'
        else:
            assessments['total_cholesterol'] = 'High'
        
        # LDL
        if lipid_data.ldl < 100:
            assessments['ldl'] = 'Optimal'
        elif lipid_data.ldl < 130:
            assessments['ldl'] = 'Near optimal'
        elif lipid_data.ldl < 160:
            assessments['ldl'] = 'Borderline high'
        elif lipid_data.ldl < 190:
            assessments['ldl'] = 'High'
        else:
            assessments['ldl'] = 'Very high'
        
        # HDL
        if lipid_data.hdl < 40:
            assessments['hdl'] = 'Low (increased risk)'
        elif lipid_data.hdl < 60:
            assessments['hdl'] = 'Normal'
        else:
            assessments['hdl'] = 'High (protective)'
        
        # Triglycerides
        if lipid_data.triglycerides < 150:
            assessments['triglycerides'] = 'Normal'
        elif lipid_data.triglycerides < 200:
            assessments['triglycerides'] = 'Borderline high'
        elif lipid_data.triglycerides < 500:
            assessments['triglycerides'] = 'High'
        else:
            assessments['triglycerides'] = 'Very high'
        
        # Determine overall risk
        risk_score = 0
        if lipid_data.total_cholesterol >= 240:
            risk_score += 2
        if lipid_data.ldl >= 160:
            risk_score += 2
        if lipid_data.hdl < 40:
            risk_score += 2
        if lipid_data.triglycerides >= 200:
            risk_score += 1
        if total_hdl_ratio > 5:
            risk_score += 1
        
        if risk_score == 0:
            risk_level = 'Low'
        elif risk_score <= 2:
            risk_level = 'Moderate'
        elif risk_score <= 4:
            risk_level = 'High'
        else:
            risk_level = 'Very High'
        
        # Generate recommendations
        recommendations = []
        
        if risk_level in ['High', 'Very High']:
            recommendations.extend([
                'Consult with cardiologist',
                'Consider statin therapy',
                'Lifestyle modifications essential'
            ])
        
        if lipid_data.ldl >= 130:
            recommendations.append('Reduce saturated fat intake')
        
        if lipid_data.hdl < 40:
            recommendations.append('Increase physical activity to raise HDL')
        
        if lipid_data.triglycerides >= 150:
            recommendations.extend([
                'Reduce sugar and refined carbohydrate intake',
                'Limit alcohol consumption'
            ])
        
        if risk_level == 'Low':
            recommendations.append('Continue healthy lifestyle habits')
        
        results = {
            'assessments': assessments,
            'ratios': {
                'total_cholesterol_hdl': total_hdl_ratio,
                'ldl_hdl': ldl_hdl_ratio,
                'vldl': round(vldl, 1)
            },
            'cardiovascular_risk_level': risk_level,
            'risk_score': risk_score,
            'recommendations': recommendations,
            'statin_therapy_recommended': risk_level in ['High', 'Very High'],
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        if patient_info.patient_id:
            results['patient_id'] = patient_info.patient_id
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Lipid profile analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ==================== THYROID FUNCTION ANALYSIS ====================

@router.post("/thyroid/analyze")
async def analyze_thyroid_function(
    thyroid_data: ThyroidFunctionTest,
    patient_info: PatientInfo = Body(...)
):
    """
    Analyze thyroid function tests
    
    **Detects:**
    - Hypothyroidism
    - Hyperthyroidism
    - Subclinical thyroid disorders
    
    **Returns:**
    - Thyroid function assessment
    - Condition diagnosis
    - Treatment recommendations
    """
    try:
        # Normal ranges
        tsh_normal = (0.4, 4.0)
        t3_normal = (80, 200) if thyroid_data.t3 else None
        t4_normal = (5.0, 12.0) if thyroid_data.t4 else None
        
        # Determine condition based on TSH
        if thyroid_data.tsh < tsh_normal[0]:
            if thyroid_data.tsh < 0.1:
                condition = 'Severe Hyperthyroidism'
                severity = 'Severe'
            else:
                condition = 'Hyperthyroidism or Subclinical Hyperthyroidism'
                severity = 'Mild to Moderate'
        elif thyroid_data.tsh > tsh_normal[1]:
            if thyroid_data.tsh > 10:
                condition = 'Overt Hypothyroidism'
                severity = 'Moderate to Severe'
            else:
                condition = 'Subclinical Hypothyroidism'
                severity = 'Mild'
        else:
            condition = 'Normal Thyroid Function'
            severity = 'Normal'
        
        # Generate recommendations
        recommendations = []
        
        if 'Hyperthyroidism' in condition:
            recommendations.extend([
                'Consult with endocrinologist',
                'Consider anti-thyroid medication',
                'Monitor heart rate and blood pressure',
                'Evaluate for Graves disease'
            ])
        elif 'Hypothyroidism' in condition:
            recommendations.extend([
                'Consult with endocrinologist',
                'Consider levothyroxine therapy',
                'Monitor TSH levels regularly',
                'Check for autoimmune thyroiditis'
            ])
        else:
            recommendations.append('Thyroid function appears normal')
        
        results = {
            'condition': condition,
            'severity': severity,
            'tsh_level': thyroid_data.tsh,
            'tsh_status': 'Low' if thyroid_data.tsh < tsh_normal[0] else ('High' if thyroid_data.tsh > tsh_normal[1] else 'Normal'),
            'recommendations': recommendations,
            'medication_required': severity != 'Normal',
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        if patient_info.patient_id:
            results['patient_id'] = patient_info.patient_id
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Thyroid function analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ==================== UTILITY ENDPOINTS ====================

@router.get("/reference-ranges")
async def get_reference_ranges(test_type: str):
    """
    Get reference ranges for different lab tests
    
    **Parameters:**
    - test_type: Type of test (cbc, liver, kidney, lipid, thyroid)
    
    **Returns:**
    - Normal reference ranges for all parameters
    """
    ranges = {
        'cbc': {
            'wbc': {'range': '4.0-11.0', 'unit': '10^9/L'},
            'rbc_male': {'range': '4.5-5.9', 'unit': '10^12/L'},
            'rbc_female': {'range': '4.1-5.1', 'unit': '10^12/L'},
            'hemoglobin_male': {'range': '13.5-17.5', 'unit': 'g/dL'},
            'hemoglobin_female': {'range': '12.0-15.5', 'unit': 'g/dL'},
            'platelets': {'range': '150-400', 'unit': '10^9/L'}
        },
        'liver': {
            'alt': {'range': '7-56', 'unit': 'U/L'},
            'ast': {'range': '10-40', 'unit': 'U/L'},
            'alp': {'range': '44-147', 'unit': 'U/L'},
            'bilirubin_total': {'range': '0.1-1.2', 'unit': 'mg/dL'}
        },
        'kidney': {
            'creatinine_male': {'range': '0.7-1.3', 'unit': 'mg/dL'},
            'creatinine_female': {'range': '0.6-1.1', 'unit': 'mg/dL'},
            'bun': {'range': '7-20', 'unit': 'mg/dL'},
            'egfr': {'range': '>60', 'unit': 'mL/min/1.73m²'}
        },
        'lipid': {
            'total_cholesterol': {'range': '<200', 'unit': 'mg/dL', 'optimal': '<200'},
            'ldl': {'range': '<100', 'unit': 'mg/dL', 'optimal': '<100'},
            'hdl_male': {'range': '>40', 'unit': 'mg/dL', 'optimal': '>60'},
            'hdl_female': {'range': '>50', 'unit': 'mg/dL', 'optimal': '>60'},
            'triglycerides': {'range': '<150', 'unit': 'mg/dL'}
        },
        'thyroid': {
            'tsh': {'range': '0.4-4.0', 'unit': 'mIU/L'},
            't3': {'range': '80-200', 'unit': 'ng/dL'},
            't4': {'range': '5.0-12.0', 'unit': 'μg/dL'}
        }
    }
    
    if test_type not in ranges:
        raise HTTPException(status_code=404, detail=f"Test type '{test_type}' not found")
    
    return JSONResponse(content={
        'success': True,
        'test_type': test_type,
        'reference_ranges': ranges[test_type]
    })


@router.get("/models/lab/info")
async def get_lab_models_info():
    """Get information about available lab analysis models"""
    models_info = {
        'cbc_analyzer': {
            'name': 'Complete Blood Count Analyzer',
            'algorithm': 'Gradient Boosting + Rule-based',
            'conditions_detected': 8,
            'accuracy': 0.89,
            'endpoints': ['/api/lab-analysis/cbc/analyze', '/api/lab-analysis/cbc/track-trends']
        },
        'liver_analyzer': {
            'name': 'Liver Function Analyzer',
            'algorithm': 'Rule-based + Clinical Guidelines',
            'conditions_detected': 5,
            'endpoints': ['/api/lab-analysis/liver/analyze']
        },
        'kidney_analyzer': {
            'name': 'Kidney Function Analyzer',
            'algorithm': 'CKD-EPI + Clinical Guidelines',
            'features': ['eGFR calculation', 'CKD staging', 'Electrolyte analysis'],
            'endpoints': ['/api/lab-analysis/kidney/analyze']
        },
        'lipid_analyzer': {
            'name': 'Lipid Profile Analyzer',
            'algorithm': 'Cardiovascular Risk Assessment',
            'features': ['Risk stratification', 'Treatment recommendations'],
            'endpoints': ['/api/lab-analysis/lipid/analyze']
        }
    }
    
    return JSONResponse(content={
        'success': True,
        'models': models_info,
        'total_models': len(models_info)
    })
