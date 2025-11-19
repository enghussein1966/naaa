"""
Enhanced Database Models for Advanced AI Analysis
"""

from sqlalchemy import (
    Boolean, Column, ForeignKey, Integer, String, DateTime, Float, Text, JSON
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class AIAnalysisResult(Base):
    """
    Store AI analysis results for all types of medical data
    """
    __tablename__ = "ai_analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Analysis type
    analysis_type = Column(String, nullable=False)  # xray, mri, cbc, ecg, nlp
    analysis_subtype = Column(String)  # brain_tumor, chest, etc.
    
    # Results
    primary_diagnosis = Column(String)
    confidence_score = Column(Float)
    severity = Column(String)  # Normal, Mild, Moderate, Severe, Critical
    
    # Detailed results as JSON
    detailed_results = Column(JSON)
    
    # Recommendations
    recommendations = Column(Text)
    urgent_attention_required = Column(Boolean, default=False)
    
    # File references
    input_file_path = Column(String)
    output_file_path = Column(String)  # For segmentation masks, etc.
    
    # Metadata
    model_version = Column(String)
    processing_time_seconds = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    reviewed_by_doctor = Column(Boolean, default=False)
    doctor_notes = Column(Text)
    
    # Relationships
    patient = relationship("Patient", back_populates="ai_analyses")
    user = relationship("User", back_populates="ai_analyses")


class XRayAnalysis(Base):
    """
    Detailed X-ray analysis results
    """
    __tablename__ = "xray_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("ai_analysis_results.id"), unique=True)
    
    # Detected conditions with probabilities
    normal_probability = Column(Float)
    pneumonia_bacterial_probability = Column(Float)
    pneumonia_viral_probability = Column(Float)
    tuberculosis_probability = Column(Float)
    lung_cancer_probability = Column(Float)
    covid19_probability = Column(Float)
    
    # Image quality metrics
    image_quality_score = Column(Float)
    contrast_score = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MRIAnalysis(Base):
    """
    MRI/CT scan analysis results
    """
    __tablename__ = "mri_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("ai_analysis_results.id"), unique=True)
    
    # Tumor detection
    tumor_detected = Column(Boolean)
    tumor_area_pixels = Column(Integer)
    tumor_percentage = Column(Float)
    tumor_volume_ml = Column(Float)
    
    # Tumor classification
    necrotic_volume = Column(Integer, default=0)
    edema_volume = Column(Integer, default=0)
    enhancing_volume = Column(Integer, default=0)
    
    # Bounding boxes (stored as JSON)
    bounding_boxes = Column(JSON)
    
    # Segmentation mask path
    segmentation_mask_path = Column(String)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CBCAnalysis(Base):
    """
    Complete Blood Count analysis results
    """
    __tablename__ = "cbc_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("ai_analysis_results.id"), unique=True)
    
    # CBC values
    wbc = Column(Float)
    rbc = Column(Float)
    hemoglobin = Column(Float)
    hematocrit = Column(Float)
    mcv = Column(Float)
    mch = Column(Float)
    mchc = Column(Float)
    platelets = Column(Float)
    neutrophils = Column(Float)
    lymphocytes = Column(Float)
    monocytes = Column(Float)
    eosinophils = Column(Float)
    basophils = Column(Float)
    rdw = Column(Float)
    
    # Derived features
    nlr = Column(Float)  # Neutrophil-to-Lymphocyte Ratio
    plr = Column(Float)  # Platelet-to-Lymphocyte Ratio
    
    # Abnormalities (stored as JSON)
    abnormalities = Column(JSON)
    abnormality_count = Column(Integer)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ECGAnalysis(Base):
    """
    ECG signal analysis results
    """
    __tablename__ = "ecg_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("ai_analysis_results.id"), unique=True)
    
    # Arrhythmia classification probabilities
    normal_probability = Column(Float)
    atrial_fibrillation_probability = Column(Float)
    atrial_flutter_probability = Column(Float)
    ventricular_tachycardia_probability = Column(Float)
    ventricular_fibrillation_probability = Column(Float)
    pvc_probability = Column(Float)
    pac_probability = Column(Float)
    bradycardia_probability = Column(Float)
    tachycardia_probability = Column(Float)
    av_block_probability = Column(Float)
    
    # Heart rate variability features
    mean_rr = Column(Float)
    std_rr = Column(Float)
    rmssd = Column(Float)
    heart_rate = Column(Float)
    pnn50 = Column(Float)
    
    # Frequency domain features
    lf_power = Column(Float)
    hf_power = Column(Float)
    lf_hf_ratio = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MedicalTextAnalysis(Base):
    """
    Medical text/report analysis results
    """
    __tablename__ = "medical_text_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("ai_analysis_results.id"), unique=True)
    
    # Original text
    original_text = Column(Text)
    text_length = Column(Integer)
    word_count = Column(Integer)
    
    # Generated summary
    summary = Column(Text)
    
    # Specialty classification
    specialty = Column(String)
    specialty_confidence = Column(Float)
    
    # Extracted entities (stored as JSON)
    diseases = Column(JSON)
    medications = Column(JSON)
    symptoms = Column(JSON)
    procedures = Column(JSON)
    lab_tests = Column(JSON)
    vital_signs = Column(JSON)
    
    # Treatment plan
    treatment_plan = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ModelPerformanceMetrics(Base):
    """
    Track model performance over time
    """
    __tablename__ = "model_performance_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    
    model_name = Column(String, nullable=False)
    model_version = Column(String)
    model_type = Column(String)  # xray, mri, cbc, etc.
    
    # Performance metrics
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    auc_roc = Column(Float)
    
    # Evaluation dataset info
    dataset_size = Column(Integer)
    evaluation_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Additional metrics (stored as JSON)
    detailed_metrics = Column(JSON)
    
    notes = Column(Text)


class AIModelTrainingJob(Base):
    """
    Track model training jobs
    """
    __tablename__ = "ai_model_training_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    model_name = Column(String, nullable=False)
    model_type = Column(String)
    
    # Training status
    status = Column(String)  # queued, running, completed, failed
    progress_percentage = Column(Float, default=0.0)
    
    # Training parameters (stored as JSON)
    training_params = Column(JSON)
    
    # Results
    final_accuracy = Column(Float)
    final_loss = Column(Float)
    training_time_seconds = Column(Float)
    
    # File paths
    model_weights_path = Column(String)
    training_log_path = Column(String)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # User who initiated training
    initiated_by = Column(Integer, ForeignKey("users.id"))


# Add relationships to existing models
# These would be added to the Patient and User models

# Patient.ai_analyses = relationship("AIAnalysisResult", back_populates="patient")
# User.ai_analyses = relationship("AIAnalysisResult", back_populates="user")
