from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# Base and Create Schemas for Laboratory
class LaboratoryBase(BaseModel):
    name: str
    location: str
    phone: str

class LaboratoryCreate(LaboratoryBase):
    """Schema used when creating a new Laboratory. Inherits fields from LaboratoryBase.

    Keeping this as a dedicated class makes it explicit in the API surface and
    gives a place to add create-only validators later if needed.
    """
    ...

class Laboratory(LaboratoryBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True

# Base and Create Schemas for DiagnosticResult
class DiagnosticResultBase(BaseModel):
    result_summary: str
    confidence_score: float
    ai_model_version: str

class DiagnosticResultCreate(DiagnosticResultBase):
    test_id: int

class DiagnosticResult(DiagnosticResultBase):
    id: int
    result_date: datetime
    test_id: int

    class Config:
        orm_mode = True

# Base and Create Schemas for MedicalTest
class MedicalTestBase(BaseModel):
    test_type: str
    status: Optional[str] = "Pending"

class MedicalTestCreate(MedicalTestBase):
    patient_id: int

class MedicalTest(MedicalTestBase):
    id: int
    submission_date: datetime
    patient_id: int
    diagnostic_results: List[DiagnosticResult] = []

    class Config:
        orm_mode = True

# Base and Create Schemas for Patient
class PatientBase(BaseModel):
    full_name: str
    date_of_birth: datetime
    gender: str

class PatientCreate(PatientBase):
    """Schema used when creating a new Patient.

    The owning user id is provided via the API path (user_id) so it's intentionally
    omitted from this create schema.
    """
    ...

class Patient(PatientBase):
    id: int
    owner_id: int
    medical_tests: List[MedicalTest] = []

    class Config:
        orm_mode = True

# Base and Create Schemas for User
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    patients: List[Patient] = []

    class Config:
        orm_mode = True

# Schema for JWT Token
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
