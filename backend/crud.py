from sqlalchemy.orm import Session

from . import models, schemas
from .security import get_password_hash, verify_password


def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: schemas.UserCreate):
    # Hash password before storing
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email=email)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def get_patients(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Patient).offset(skip).limit(limit).all()


def create_user_patient(db: Session, patient: schemas.PatientCreate, user_id: int):
    db_patient = models.Patient(**patient.dict(), owner_id=user_id)
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

def get_laboratories(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Laboratory).offset(skip).limit(limit).all()


def create_laboratory(db: Session, laboratory: schemas.LaboratoryCreate):
    db_laboratory = models.Laboratory(**laboratory.dict())
    db.add(db_laboratory)
    db.commit()
    db.refresh(db_laboratory)
    return db_laboratory

def get_medical_tests(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.MedicalTest).offset(skip).limit(limit).all()


def create_medical_test(db: Session, medical_test: schemas.MedicalTestCreate):
    db_medical_test = models.MedicalTest(**medical_test.dict())
    db.add(db_medical_test)
    db.commit()
    db.refresh(db_medical_test)
    return db_medical_test


def get_diagnostic_results(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.DiagnosticResult).offset(skip).limit(limit).all()


def create_diagnostic_result(db: Session, diagnostic_result: schemas.DiagnosticResultCreate):
    db_diagnostic_result = models.DiagnosticResult(**diagnostic_result.dict())
    db.add(db_diagnostic_result)
    db.commit()
    db.refresh(db_diagnostic_result)
    return db_diagnostic_result
