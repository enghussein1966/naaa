-- Migration: Add AI Analysis Tables
-- Date: 2024
-- Description: Add tables for storing advanced AI analysis results

-- Main AI Analysis Results Table
CREATE TABLE IF NOT EXISTS ai_analysis_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    analysis_type VARCHAR(50) NOT NULL,
    analysis_subtype VARCHAR(50),
    primary_diagnosis VARCHAR(200),
    confidence_score FLOAT,
    severity VARCHAR(20),
    detailed_results JSON,
    recommendations TEXT,
    urgent_attention_required BOOLEAN DEFAULT 0,
    input_file_path VARCHAR(500),
    output_file_path VARCHAR(500),
    model_version VARCHAR(50),
    processing_time_seconds FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_by_doctor BOOLEAN DEFAULT 0,
    doctor_notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_ai_analysis_patient ON ai_analysis_results(patient_id);
CREATE INDEX idx_ai_analysis_type ON ai_analysis_results(analysis_type);
CREATE INDEX idx_ai_analysis_created ON ai_analysis_results(created_at);

-- X-Ray Analysis Details
CREATE TABLE IF NOT EXISTS xray_analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER UNIQUE NOT NULL,
    normal_probability FLOAT,
    pneumonia_bacterial_probability FLOAT,
    pneumonia_viral_probability FLOAT,
    tuberculosis_probability FLOAT,
    lung_cancer_probability FLOAT,
    covid19_probability FLOAT,
    image_quality_score FLOAT,
    contrast_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ai_analysis_results(id)
);

-- MRI/CT Analysis Details
CREATE TABLE IF NOT EXISTS mri_analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER UNIQUE NOT NULL,
    tumor_detected BOOLEAN,
    tumor_area_pixels INTEGER,
    tumor_percentage FLOAT,
    tumor_volume_ml FLOAT,
    necrotic_volume INTEGER DEFAULT 0,
    edema_volume INTEGER DEFAULT 0,
    enhancing_volume INTEGER DEFAULT 0,
    bounding_boxes JSON,
    segmentation_mask_path VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ai_analysis_results(id)
);

-- CBC Analysis Details
CREATE TABLE IF NOT EXISTS cbc_analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER UNIQUE NOT NULL,
    wbc FLOAT,
    rbc FLOAT,
    hemoglobin FLOAT,
    hematocrit FLOAT,
    mcv FLOAT,
    mch FLOAT,
    mchc FLOAT,
    platelets FLOAT,
    neutrophils FLOAT,
    lymphocytes FLOAT,
    monocytes FLOAT,
    eosinophils FLOAT,
    basophils FLOAT,
    rdw FLOAT,
    nlr FLOAT,
    plr FLOAT,
    abnormalities JSON,
    abnormality_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ai_analysis_results(id)
);

-- ECG Analysis Details
CREATE TABLE IF NOT EXISTS ecg_analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER UNIQUE NOT NULL,
    normal_probability FLOAT,
    atrial_fibrillation_probability FLOAT,
    atrial_flutter_probability FLOAT,
    ventricular_tachycardia_probability FLOAT,
    ventricular_fibrillation_probability FLOAT,
    pvc_probability FLOAT,
    pac_probability FLOAT,
    bradycardia_probability FLOAT,
    tachycardia_probability FLOAT,
    av_block_probability FLOAT,
    mean_rr FLOAT,
    std_rr FLOAT,
    rmssd FLOAT,
    heart_rate FLOAT,
    pnn50 FLOAT,
    lf_power FLOAT,
    hf_power FLOAT,
    lf_hf_ratio FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ai_analysis_results(id)
);

-- Medical Text Analysis Details
CREATE TABLE IF NOT EXISTS medical_text_analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER UNIQUE NOT NULL,
    original_text TEXT,
    text_length INTEGER,
    word_count INTEGER,
    summary TEXT,
    specialty VARCHAR(100),
    specialty_confidence FLOAT,
    diseases JSON,
    medications JSON,
    symptoms JSON,
    procedures JSON,
    lab_tests JSON,
    vital_signs JSON,
    treatment_plan TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ai_analysis_results(id)
);

-- Model Performance Metrics
CREATE TABLE IF NOT EXISTS model_performance_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50),
    model_type VARCHAR(50),
    accuracy FLOAT,
    precision FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    auc_roc FLOAT,
    dataset_size INTEGER,
    evaluation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    detailed_metrics JSON,
    notes TEXT
);

-- AI Model Training Jobs
CREATE TABLE IF NOT EXISTS ai_model_training_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name VARCHAR(100) NOT NULL,
    model_type VARCHAR(50),
    status VARCHAR(20),
    progress_percentage FLOAT DEFAULT 0.0,
    training_params JSON,
    final_accuracy FLOAT,
    final_loss FLOAT,
    training_time_seconds FLOAT,
    model_weights_path VARCHAR(500),
    training_log_path VARCHAR(500),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    initiated_by INTEGER,
    FOREIGN KEY (initiated_by) REFERENCES users(id)
);

CREATE INDEX idx_training_jobs_status ON ai_model_training_jobs(status);
CREATE INDEX idx_training_jobs_model ON ai_model_training_jobs(model_name);
