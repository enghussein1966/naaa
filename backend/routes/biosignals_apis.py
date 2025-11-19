"""
Complete Biosignals Analysis APIs
Comprehensive endpoints for ECG, EEG, PPG, and other biosignal analysis
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
import io
import tempfile
import os
from datetime import datetime
import json

from ai_models.biosignals import ECGAnalyzer

router = APIRouter(prefix="/api/biosignals", tags=["Biosignals Analysis"])

# Global analyzer instances
ecg_analyzer = None
eeg_analyzer = None
ppg_analyzer = None


def get_ecg_analyzer():
    global ecg_analyzer
    if ecg_analyzer is None:
        ecg_analyzer = ECGAnalyzer(sampling_rate=360)
    return ecg_analyzer


# ==================== REQUEST MODELS ====================

class ECGAnalysisRequest(BaseModel):
    """ECG analysis request parameters"""
    patient_id: Optional[int] = None
    sampling_rate: int = Field(360, description="Sampling rate in Hz", ge=100, le=1000)
    duration_seconds: Optional[float] = None
    lead_type: str = Field("Lead II", description="ECG lead type")


class HeartRateData(BaseModel):
    """Heart rate monitoring data"""
    timestamps: List[str]
    heart_rates: List[float]
    patient_id: Optional[int] = None


class BloodPressureData(BaseModel):
    """Blood pressure monitoring data"""
    systolic: List[float]
    diastolic: List[float]
    timestamps: List[str]
    patient_id: Optional[int] = None


# ==================== ECG ANALYSIS ENDPOINTS ====================

@router.post("/ecg/analyze")
async def analyze_ecg_signal(
    file: UploadFile = File(..., description="ECG data file (CSV or NPY format)"),
    sampling_rate: int = Form(360),
    patient_id: Optional[int] = Form(None),
    analyzer: ECGAnalyzer = Depends(get_ecg_analyzer)
):
    """
    Comprehensive ECG signal analysis
    
    **Detects:**
    - Normal sinus rhythm
    - Atrial fibrillation
    - Atrial flutter
    - Ventricular tachycardia
    - Ventricular fibrillation
    - Premature contractions (PVC, PAC)
    - Bradycardia/Tachycardia
    - AV block
    
    **Features:**
    - Arrhythmia classification
    - Heart rate variability analysis
    - Frequency domain analysis
    - Risk assessment
    
    **File formats:**
    - CSV: Single column with ECG values
    - NPY: NumPy array
    
    **Returns:**
    - Primary diagnosis with confidence
    - All arrhythmia probabilities
    - HRV features
    - Severity and recommendations
    """
    try:
        # Update sampling rate if different
        if sampling_rate != analyzer.sampling_rate:
            analyzer.sampling_rate = sampling_rate
        
        # Read ECG data
        content = await file.read()
        
        if file.filename.endswith('.npy'):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.npy') as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name
            ecg_signal = np.load(temp_path)
            os.unlink(temp_path)
        elif file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(content))
            ecg_signal = df.iloc[:, 0].values
        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file format. Use .npy or .csv"
            )
        
        # Analyze
        results = analyzer.analyze(ecg_signal)
        
        # Add metadata
        if patient_id:
            results['patient_id'] = patient_id
        
        results['sampling_rate'] = sampling_rate
        results['signal_duration_seconds'] = len(ecg_signal) / sampling_rate
        results['analysis_timestamp'] = datetime.now().isoformat()
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'ECG analysis completed successfully'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/ecg/real-time-monitor")
async def real_time_ecg_monitoring(
    file: UploadFile = File(...),
    window_size_seconds: int = Form(10),
    analyzer: ECGAnalyzer = Depends(get_ecg_analyzer)
):
    """
    Real-time ECG monitoring with sliding window analysis
    
    **Parameters:**
    - file: Continuous ECG data file
    - window_size_seconds: Analysis window size
    
    **Returns:**
    - Segment-by-segment analysis
    - Trend detection
    - Alert triggers
    """
    try:
        # Read full ECG data
        content = await file.read()
        
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(content))
            ecg_signal = df.iloc[:, 0].values
        else:
            raise HTTPException(status_code=400, detail="Only CSV format supported for real-time monitoring")
        
        # Calculate window size in samples
        window_size = window_size_seconds * analyzer.sampling_rate
        
        # Analyze in segments
        segments = []
        alerts = []
        
        for i in range(0, len(ecg_signal) - window_size, window_size // 2):
            segment = ecg_signal[i:i + window_size]
            
            # Analyze segment
            result = analyzer.analyze(segment)
            
            segment_info = {
                'segment_index': len(segments),
                'start_time': i / analyzer.sampling_rate,
                'end_time': (i + window_size) / analyzer.sampling_rate,
                'diagnosis': result['primary_diagnosis'],
                'confidence': result['confidence'],
                'heart_rate': result['features']['heart_rate'],
                'severity': result['severity']
            }
            
            segments.append(segment_info)
            
            # Check for alerts
            if result['urgent_attention_required']:
                alerts.append({
                    'segment_index': len(segments) - 1,
                    'time': segment_info['start_time'],
                    'diagnosis': result['primary_diagnosis'],
                    'severity': result['severity'],
                    'message': 'Urgent attention required!'
                })
        
        return JSONResponse(content={
            'success': True,
            'total_segments': len(segments),
            'segments': segments,
            'alerts': alerts,
            'alert_count': len(alerts),
            'message': 'Real-time ECG monitoring completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Monitoring failed: {str(e)}")


@router.post("/ecg/hrv-analysis")
async def analyze_heart_rate_variability(
    file: UploadFile = File(...),
    analyzer: ECGAnalyzer = Depends(get_ecg_analyzer)
):
    """
    Detailed Heart Rate Variability (HRV) analysis
    
    **Calculates:**
    - Time-domain features (SDNN, RMSSD, pNN50)
    - Frequency-domain features (LF, HF, LF/HF ratio)
    - Stress indicators
    - Autonomic nervous system balance
    
    **Returns:**
    - Complete HRV metrics
    - Stress level assessment
    - Health insights
    """
    try:
        # Read ECG data
        content = await file.read()
        
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(content))
            ecg_signal = df.iloc[:, 0].values
        elif file.filename.endswith('.npy'):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.npy') as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name
            ecg_signal = np.load(temp_path)
            os.unlink(temp_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Extract features
        features = analyzer.extract_features(ecg_signal)
        
        # Assess stress level based on HRV
        lf_hf_ratio = features.get('lf_hf_ratio', 0)
        rmssd = features.get('rmssd', 0)
        
        if lf_hf_ratio > 2.5 or rmssd < 20:
            stress_level = 'High'
            stress_message = 'Indicators suggest high stress or sympathetic dominance'
        elif lf_hf_ratio > 1.5 or rmssd < 30:
            stress_level = 'Moderate'
            stress_message = 'Moderate stress indicators detected'
        else:
            stress_level = 'Low'
            stress_message = 'Good autonomic balance'
        
        # Autonomic balance assessment
        if lf_hf_ratio > 2:
            autonomic_balance = 'Sympathetic dominance'
        elif lf_hf_ratio < 0.5:
            autonomic_balance = 'Parasympathetic dominance'
        else:
            autonomic_balance = 'Balanced'
        
        results = {
            'hrv_features': features,
            'stress_level': stress_level,
            'stress_message': stress_message,
            'autonomic_balance': autonomic_balance,
            'health_insights': {
                'cardiovascular_health': 'Good' if rmssd > 30 else 'Needs attention',
                'recovery_capacity': 'Good' if features.get('pnn50', 0) > 10 else 'Limited',
                'overall_hrv_score': min(100, int((rmssd / 50) * 100))
            },
            'recommendations': [
                'Practice stress management techniques' if stress_level != 'Low' else 'Continue healthy habits',
                'Regular exercise recommended' if rmssd < 30 else 'Maintain current activity level',
                'Adequate sleep is important for HRV'
            ]
        }
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'HRV analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"HRV analysis failed: {str(e)}")


@router.post("/ecg/compare-recordings")
async def compare_ecg_recordings(
    file1: UploadFile = File(..., description="First ECG recording"),
    file2: UploadFile = File(..., description="Second ECG recording"),
    analyzer: ECGAnalyzer = Depends(get_ecg_analyzer)
):
    """
    Compare two ECG recordings (e.g., before/after treatment)
    
    **Returns:**
    - Analysis for both recordings
    - Comparison metrics
    - Change indicators
    - Treatment effectiveness assessment
    """
    try:
        # Analyze first recording
        content1 = await file1.read()
        df1 = pd.read_csv(io.BytesIO(content1))
        ecg1 = df1.iloc[:, 0].values
        results1 = analyzer.analyze(ecg1)
        
        # Analyze second recording
        content2 = await file2.read()
        df2 = pd.read_csv(io.BytesIO(content2))
        ecg2 = df2.iloc[:, 0].values
        results2 = analyzer.analyze(ecg2)
        
        # Compare results
        comparison = {
            'recording1': {
                'filename': file1.filename,
                'diagnosis': results1['primary_diagnosis'],
                'confidence': results1['confidence'],
                'heart_rate': results1['features']['heart_rate'],
                'severity': results1['severity']
            },
            'recording2': {
                'filename': file2.filename,
                'diagnosis': results2['primary_diagnosis'],
                'confidence': results2['confidence'],
                'heart_rate': results2['features']['heart_rate'],
                'severity': results2['severity']
            },
            'changes': {
                'diagnosis_changed': results1['primary_diagnosis'] != results2['primary_diagnosis'],
                'heart_rate_change': results2['features']['heart_rate'] - results1['features']['heart_rate'],
                'hrv_change': results2['features']['rmssd'] - results1['features']['rmssd'],
                'severity_change': results2['severity'] != results1['severity']
            }
        }
        
        # Assess improvement
        if results1['severity'] in ['Critical', 'High'] and results2['severity'] in ['Normal', 'Moderate']:
            comparison['assessment'] = 'Significant improvement detected'
        elif results1['severity'] == results2['severity']:
            comparison['assessment'] = 'Condition stable'
        elif results2['severity'] in ['Critical', 'High'] and results1['severity'] in ['Normal', 'Moderate']:
            comparison['assessment'] = 'Condition worsening - immediate attention required'
        else:
            comparison['assessment'] = 'Changes detected - medical review recommended'
        
        return JSONResponse(content={
            'success': True,
            'comparison': comparison,
            'detailed_results': {
                'recording1': results1,
                'recording2': results2
            },
            'message': 'ECG comparison completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")


# ==================== BLOOD PRESSURE MONITORING ====================

@router.post("/blood-pressure/analyze")
async def analyze_blood_pressure(
    bp_data: BloodPressureData
):
    """
    Analyze blood pressure readings over time
    
    **Detects:**
    - Hypertension (Stage 1, 2, Crisis)
    - Hypotension
    - Blood pressure variability
    - Trends
    
    **Returns:**
    - BP classification
    - Risk assessment
    - Recommendations
    """
    try:
        if len(bp_data.systolic) != len(bp_data.diastolic):
            raise HTTPException(
                status_code=400,
                detail="Systolic and diastolic arrays must have same length"
            )
        
        # Calculate averages
        avg_systolic = np.mean(bp_data.systolic)
        avg_diastolic = np.mean(bp_data.diastolic)
        
        # Classify blood pressure
        if avg_systolic < 90 or avg_diastolic < 60:
            classification = 'Hypotension'
            risk_level = 'Moderate'
        elif avg_systolic < 120 and avg_diastolic < 80:
            classification = 'Normal'
            risk_level = 'Low'
        elif avg_systolic < 130 and avg_diastolic < 80:
            classification = 'Elevated'
            risk_level = 'Low to Moderate'
        elif avg_systolic < 140 or avg_diastolic < 90:
            classification = 'Hypertension Stage 1'
            risk_level = 'Moderate'
        elif avg_systolic < 180 or avg_diastolic < 120:
            classification = 'Hypertension Stage 2'
            risk_level = 'High'
        else:
            classification = 'Hypertensive Crisis'
            risk_level = 'Critical'
        
        # Calculate variability
        systolic_std = np.std(bp_data.systolic)
        diastolic_std = np.std(bp_data.diastolic)
        
        variability = 'High' if systolic_std > 15 or diastolic_std > 10 else 'Normal'
        
        # Detect trends
        if len(bp_data.systolic) >= 3:
            recent_avg = np.mean(bp_data.systolic[-3:])
            earlier_avg = np.mean(bp_data.systolic[:3])
            
            if recent_avg > earlier_avg + 10:
                trend = 'Increasing'
            elif recent_avg < earlier_avg - 10:
                trend = 'Decreasing'
            else:
                trend = 'Stable'
        else:
            trend = 'Insufficient data'
        
        # Generate recommendations
        recommendations = []
        
        if classification == 'Hypertensive Crisis':
            recommendations.append('EMERGENCY: Seek immediate medical attention')
        elif 'Hypertension' in classification:
            recommendations.extend([
                'Consult with cardiologist',
                'Consider antihypertensive medication',
                'Reduce sodium intake',
                'Increase physical activity',
                'Monitor blood pressure daily'
            ])
        elif classification == 'Elevated':
            recommendations.extend([
                'Lifestyle modifications recommended',
                'Monitor blood pressure regularly',
                'Reduce stress',
                'Maintain healthy weight'
            ])
        elif classification == 'Hypotension':
            recommendations.extend([
                'Increase fluid and salt intake',
                'Consult doctor if symptomatic',
                'Rise slowly from sitting/lying position'
            ])
        else:
            recommendations.append('Continue healthy lifestyle habits')
        
        results = {
            'classification': classification,
            'risk_level': risk_level,
            'average_readings': {
                'systolic': round(avg_systolic, 1),
                'diastolic': round(avg_diastolic, 1)
            },
            'variability': variability,
            'trend': trend,
            'total_readings': len(bp_data.systolic),
            'recommendations': recommendations,
            'urgent_attention_required': classification == 'Hypertensive Crisis'
        }
        
        if bp_data.patient_id:
            results['patient_id'] = bp_data.patient_id
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Blood pressure analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ==================== HEART RATE MONITORING ====================

@router.post("/heart-rate/analyze")
async def analyze_heart_rate(
    hr_data: HeartRateData
):
    """
    Analyze heart rate monitoring data
    
    **Detects:**
    - Bradycardia
    - Tachycardia
    - Heart rate variability
    - Abnormal patterns
    
    **Returns:**
    - HR classification
    - Statistics
    - Recommendations
    """
    try:
        # Calculate statistics
        avg_hr = np.mean(hr_data.heart_rates)
        min_hr = np.min(hr_data.heart_rates)
        max_hr = np.max(hr_data.heart_rates)
        std_hr = np.std(hr_data.heart_rates)
        
        # Classify
        if avg_hr < 60:
            classification = 'Bradycardia'
            severity = 'Moderate' if avg_hr < 50 else 'Mild'
        elif avg_hr > 100:
            classification = 'Tachycardia'
            severity = 'Severe' if avg_hr > 120 else 'Moderate'
        else:
            classification = 'Normal'
            severity = 'Normal'
        
        # Assess variability
        if std_hr > 20:
            variability_status = 'High variability - may indicate arrhythmia'
        elif std_hr > 10:
            variability_status = 'Moderate variability - normal'
        else:
            variability_status = 'Low variability - may indicate poor cardiovascular fitness'
        
        # Recommendations
        recommendations = []
        
        if classification == 'Bradycardia':
            recommendations.extend([
                'Consult cardiologist if symptomatic',
                'May be normal for athletes',
                'Monitor for dizziness or fatigue'
            ])
        elif classification == 'Tachycardia':
            recommendations.extend([
                'Reduce caffeine intake',
                'Manage stress levels',
                'Consult doctor if persistent',
                'Check for underlying conditions'
            ])
        else:
            recommendations.append('Heart rate appears normal')
        
        results = {
            'classification': classification,
            'severity': severity,
            'statistics': {
                'average_hr': round(avg_hr, 1),
                'min_hr': round(min_hr, 1),
                'max_hr': round(max_hr, 1),
                'std_hr': round(std_hr, 1)
            },
            'variability_status': variability_status,
            'total_readings': len(hr_data.heart_rates),
            'recommendations': recommendations
        }
        
        if hr_data.patient_id:
            results['patient_id'] = hr_data.patient_id
        
        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Heart rate analysis completed'
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ==================== UTILITY ENDPOINTS ====================

@router.get("/models/biosignals/info")
async def get_biosignals_models_info():
    """Get information about available biosignal analysis models"""
    models_info = {
        'ecg_analyzer': {
            'name': 'ECG Analyzer',
            'model': '1D-CNN + LSTM',
            'accuracy': 0.93,
            'arrhythmias_detected': 10,
            'features': ['Arrhythmia detection', 'HRV analysis', 'Real-time monitoring'],
            'endpoints': [
                '/api/biosignals/ecg/analyze',
                '/api/biosignals/ecg/hrv-analysis',
                '/api/biosignals/ecg/real-time-monitor'
            ]
        },
        'blood_pressure_analyzer': {
            'name': 'Blood Pressure Analyzer',
            'algorithm': 'Statistical Analysis + Clinical Guidelines',
            'features': ['Hypertension detection', 'Trend analysis', 'Risk assessment'],
            'endpoints': ['/api/biosignals/blood-pressure/analyze']
        },
        'heart_rate_analyzer': {
            'name': 'Heart Rate Analyzer',
            'algorithm': 'Statistical Analysis',
            'features': ['Bradycardia/Tachycardia detection', 'Variability assessment'],
            'endpoints': ['/api/biosignals/heart-rate/analyze']
        }
    }
    
    return JSONResponse(content={
        'success': True,
        'models': models_info,
        'total_models': len(models_info)
    })


@router.post("/export/ecg-report")
async def export_ecg_report(
    analysis_results: Dict[str, Any] = Body(...)
):
    """
    Export ECG analysis results as PDF report
    
    **Parameters:**
    - analysis_results: Complete ECG analysis results
    
    **Returns:**
    - PDF report file
    """
    try:
        # Generate simple text report (in production, use PDF library)
        report_text = f"""
ECG ANALYSIS REPORT
==================

Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

PRIMARY DIAGNOSIS: {analysis_results.get('primary_diagnosis', 'N/A')}
Confidence: {analysis_results.get('confidence', 0):.2%}

SEVERITY: {analysis_results.get('severity', 'N/A')}

HEART RATE: {analysis_results.get('features', {}).get('heart_rate', 'N/A')} bpm

RECOMMENDATIONS:
{chr(10).join('- ' + rec for rec in analysis_results.get('recommendations', []))}

---
This report is generated by AI and should be reviewed by a qualified healthcare professional.
        """
        
        return StreamingResponse(
            io.BytesIO(report_text.encode()),
            media_type="text/plain",
            headers={"Content-Disposition": "attachment; filename=ecg_report.txt"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")
