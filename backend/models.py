from sqlalchemy import (
    Boolean, Column, ForeignKey, Integer, String, DateTime, Float, Table
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


# Association table for user roles
user_roles = Table(
    'user_roles', 
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True)
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)  # Legacy field, to be deprecated
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patients = relationship("Patient", back_populates="owner")
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user")


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    users = relationship("User", secondary=user_roles, back_populates="roles")
    permissions = relationship(
        "Permission", 
        secondary="role_permissions", 
        back_populates="roles"
    )


# Association table for role permissions
role_permissions = Table(
    'role_permissions', 
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column(
        'permission_id', 
        Integer, 
        ForeignKey('permissions.id'), 
        primary_key=True
    )
)


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    roles = relationship(
        "Role", 
        secondary=role_permissions, 
        back_populates="permissions"
    )


class Laboratory(Base):
    __tablename__ = "laboratories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    location = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    date_of_birth = Column(DateTime)
    gender = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="patients")
    medical_tests = relationship("MedicalTest", back_populates="patient")


class MedicalTest(Base):
    __tablename__ = "medical_tests"

    id = Column(Integer, primary_key=True, index=True)
    test_type = Column(String, index=True)
    submission_date = Column(
        DateTime(timezone=True), 
        server_default=func.now()
    )
    status = Column(String, default="Pending")
    patient_id = Column(Integer, ForeignKey("patients.id"))

    patient = relationship("Patient", back_populates="medical_tests")
    diagnostic_results = relationship(
        "DiagnosticResult", 
        back_populates="test"
    )


class DiagnosticResult(Base):
    __tablename__ = "diagnostic_results"

    id = Column(Integer, primary_key=True, index=True)
    result_summary = Column(String)
    confidence_score = Column(Float)
    ai_model_version = Column(String)
    result_date = Column(DateTime(timezone=True), server_default=func.now())
    test_id = Column(Integer, ForeignKey("medical_tests.id"))

    test = relationship("MedicalTest", back_populates="diagnostic_results")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    resource_type = Column(String)
    resource_id = Column(Integer, nullable=True)
    details = Column(String)  # JSON string
    success = Column(Boolean, default=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)

    user = relationship("User", back_populates="audit_logs")


# ==================== AI MODELS TABLES ====================

class XRayAnalysis(Base):
    __tablename__ = "xray_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    image_path = Column(String, nullable=False)
    primary_diagnosis = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    severity = Column(String)
    all_probabilities = Column(String)  # JSON string
    recommendations = Column(String)  # JSON string
    urgent_attention = Column(Boolean, default=False)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class MRIAnalysis(Base):
    __tablename__ = "mri_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    image_path = Column(String, nullable=False)
    tumor_detected = Column(Boolean, default=False)
    tumor_volumes = Column(String)  # JSON string
    severity = Column(String)
    risk_level = Column(String)
    recommendations = Column(String)  # JSON string
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class CTAnalysis(Base):
    __tablename__ = "ct_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    image_path = Column(String, nullable=False)
    nodules_detected = Column(Integer, default=0)
    nodules_data = Column(String)  # JSON string
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class CBCAnalysis(Base):
    __tablename__ = "cbc_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    wbc = Column(Float, nullable=False)
    rbc = Column(Float, nullable=False)
    hemoglobin = Column(Float, nullable=False)
    hematocrit = Column(Float, nullable=False)
    platelets = Column(Float, nullable=False)
    primary_diagnosis = Column(String)
    confidence = Column(Float)
    severity = Column(String)
    abnormalities = Column(String)  # JSON string
    recommendations = Column(String)  # JSON string
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class LiverFunctionAnalysis(Base):
    __tablename__ = "liver_function_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    alt = Column(Float, nullable=False)
    ast = Column(Float, nullable=False)
    alp = Column(Float, nullable=False)
    bilirubin_total = Column(Float, nullable=False)
    condition = Column(String)
    severity = Column(String)
    abnormalities = Column(String)  # JSON string
    recommendations = Column(String)  # JSON string
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class KidneyFunctionAnalysis(Base):
    __tablename__ = "kidney_function_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    creatinine = Column(Float, nullable=False)
    bun = Column(Float, nullable=False)
    egfr = Column(Float)
    ckd_stage = Column(String)
    kidney_status = Column(String)
    recommendations = Column(String)  # JSON string
    urgent_attention = Column(Boolean, default=False)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class LipidProfileAnalysis(Base):
    __tablename__ = "lipid_profile_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    total_cholesterol = Column(Float, nullable=False)
    ldl = Column(Float, nullable=False)
    hdl = Column(Float, nullable=False)
    triglycerides = Column(Float, nullable=False)
    cardiovascular_risk = Column(String)
    risk_score = Column(Integer)
    recommendations = Column(String)  # JSON string
    statin_recommended = Column(Boolean, default=False)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class ECGAnalysis(Base):
    __tablename__ = "ecg_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    signal_path = Column(String, nullable=False)
    primary_diagnosis = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    severity = Column(String)
    heart_rate = Column(Float)
    hrv_features = Column(String)  # JSON string
    recommendations = Column(String)  # JSON string
    urgent_attention = Column(Boolean, default=False)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class BloodPressureAnalysis(Base):
    __tablename__ = "blood_pressure_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    avg_systolic = Column(Float, nullable=False)
    avg_diastolic = Column(Float, nullable=False)
    classification = Column(String)
    risk_level = Column(String)
    variability = Column(String)
    trend = Column(String)
    recommendations = Column(String)  # JSON string
    urgent_attention = Column(Boolean, default=False)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])


class MedicalTextAnalysis(Base):
    __tablename__ = "medical_text_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    report_type = Column(String)
    original_text = Column(String, nullable=False)
    summary = Column(String)
    specialty = Column(String)
    primary_diagnosis = Column(String)
    entities = Column(String)  # JSON string
    treatment_plan = Column(String)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    patient = relationship("Patient", foreign_keys=[patient_id])
