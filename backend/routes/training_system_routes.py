"""
واجهات برمجية لنظام التدريب التلقائي
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid

from database import get_db
from models_training_system import (
    TrainingJob, TrainingDataset, DatasetSample, TrainingEpoch,
    ModelCheckpoint, TrainingLog, AutoMLExperiment, AutoMLTrial,
    ModelRegistry, TrainingSchedule, TrainingStatus, ModelType
)

router = APIRouter(prefix="/api/training", tags=["Training System"])


# ========== Pydantic Models ==========

class TrainingJobCreate(BaseModel):
    name: str
    description: Optional[str] = None
    model_type: str
    model_architecture: str
    dataset_id: int
    hyperparameters: dict


class TrainingJobResponse(BaseModel):
    id: int
    job_id: str
    name: str
    status: str
    progress: float
    model_type: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class DatasetCreate(BaseModel):
    name: str
    description: Optional[str] = None
    data_type: str
    format: str


class DatasetResponse(BaseModel):
    id: int
    name: str
    data_type: str
    total_samples: Optional[int]
    size_mb: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


class AutoMLExperimentCreate(BaseModel):
    name: str
    model_type: str
    dataset_id: int
    search_space: dict
    num_trials: int
    optimization_metric: str


class ModelRegistryResponse(BaseModel):
    id: int
    model_id: str
    name: str
    version: str
    model_type: str
    accuracy: Optional[float]
    is_deployed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ========== Training Jobs APIs ==========

@router.post("/jobs", response_model=TrainingJobResponse)
async def create_training_job(
    job: TrainingJobCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """إنشاء وظيفة تدريب جديدة"""
    
    # التحقق من وجود Dataset
    dataset = db.query(TrainingDataset).filter(TrainingDataset.id == job.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # إنشاء Job ID فريد
    job_id = f"job_{uuid.uuid4().hex[:12]}"
    
    # إنشاء Training Job
    db_job = TrainingJob(
        job_id=job_id,
        name=job.name,
        description=job.description,
        model_type=ModelType[job.model_type.upper()],
        model_architecture=job.model_architecture,
        dataset_id=job.dataset_id,
        hyperparameters=job.hyperparameters,
        status=TrainingStatus.PENDING,
        progress=0.0
    )
    
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    # بدء التدريب في الخلفية
    background_tasks.add_task(start_training_job, db_job.id)
    
    return db_job


@router.get("/jobs", response_model=List[TrainingJobResponse])
async def list_training_jobs(
    status: Optional[str] = None,
    model_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """قائمة وظائف التدريب"""
    
    query = db.query(TrainingJob)
    
    if status:
        query = query.filter(TrainingJob.status == TrainingStatus[status.upper()])
    
    if model_type:
        query = query.filter(TrainingJob.model_type == ModelType[model_type.upper()])
    
    jobs = query.order_by(TrainingJob.created_at.desc()).offset(skip).limit(limit).all()
    
    return jobs


@router.get("/jobs/{job_id}")
async def get_training_job(job_id: str, db: Session = Depends(get_db)):
    """تفاصيل وظيفة تدريب"""
    
    job = db.query(TrainingJob).filter(TrainingJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Training job not found")
    
    # جلب Epochs
    epochs = db.query(TrainingEpoch).filter(TrainingEpoch.job_id == job.id).order_by(TrainingEpoch.epoch_number).all()
    
    # جلب Checkpoints
    checkpoints = db.query(ModelCheckpoint).filter(ModelCheckpoint.job_id == job.id).order_by(ModelCheckpoint.created_at.desc()).all()
    
    # جلب Logs الأخيرة
    logs = db.query(TrainingLog).filter(TrainingLog.job_id == job.id).order_by(TrainingLog.timestamp.desc()).limit(50).all()
    
    return {
        "job": job,
        "epochs": epochs,
        "checkpoints": checkpoints,
        "logs": logs
    }


@router.post("/jobs/{job_id}/cancel")
async def cancel_training_job(job_id: str, db: Session = Depends(get_db)):
    """إلغاء وظيفة تدريب"""
    
    job = db.query(TrainingJob).filter(TrainingJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Training job not found")
    
    if job.status in [TrainingStatus.COMPLETED, TrainingStatus.FAILED, TrainingStatus.CANCELLED]:
        raise HTTPException(status_code=400, detail="Job cannot be cancelled")
    
    job.status = TrainingStatus.CANCELLED
    db.commit()
    
    return {"message": "Training job cancelled successfully"}


@router.delete("/jobs/{job_id}")
async def delete_training_job(job_id: str, db: Session = Depends(get_db)):
    """حذف وظيفة تدريب"""
    
    job = db.query(TrainingJob).filter(TrainingJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Training job not found")
    
    db.delete(job)
    db.commit()
    
    return {"message": "Training job deleted successfully"}


# ========== Datasets APIs ==========

@router.post("/datasets", response_model=DatasetResponse)
async def create_dataset(dataset: DatasetCreate, db: Session = Depends(get_db)):
    """إنشاء مجموعة بيانات جديدة"""
    
    db_dataset = TrainingDataset(
        name=dataset.name,
        description=dataset.description,
        data_type=dataset.data_type,
        format=dataset.format,
        total_samples=0,
        is_processed=False
    )
    
    db.add(db_dataset)
    db.commit()
    db.refresh(db_dataset)
    
    return db_dataset


@router.get("/datasets", response_model=List[DatasetResponse])
async def list_datasets(
    data_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """قائمة مجموعات البيانات"""
    
    query = db.query(TrainingDataset)
    
    if data_type:
        query = query.filter(TrainingDataset.data_type == data_type)
    
    datasets = query.order_by(TrainingDataset.created_at.desc()).offset(skip).limit(limit).all()
    
    return datasets


@router.get("/datasets/{dataset_id}")
async def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """تفاصيل مجموعة بيانات"""
    
    dataset = db.query(TrainingDataset).filter(TrainingDataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # إحصائيات
    total_samples = db.query(DatasetSample).filter(DatasetSample.dataset_id == dataset_id).count()
    train_count = db.query(DatasetSample).filter(DatasetSample.dataset_id == dataset_id, DatasetSample.split == "train").count()
    val_count = db.query(DatasetSample).filter(DatasetSample.dataset_id == dataset_id, DatasetSample.split == "val").count()
    test_count = db.query(DatasetSample).filter(DatasetSample.dataset_id == dataset_id, DatasetSample.split == "test").count()
    
    return {
        "dataset": dataset,
        "statistics": {
            "total_samples": total_samples,
            "train_count": train_count,
            "val_count": val_count,
            "test_count": test_count
        }
    }


@router.post("/datasets/{dataset_id}/upload")
async def upload_dataset_samples(
    dataset_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """رفع عينات إلى مجموعة بيانات"""
    
    dataset = db.query(TrainingDataset).filter(TrainingDataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    uploaded_files = []
    
    for file in files:
        # حفظ الملف
        file_path = f"/data/datasets/{dataset_id}/{file.filename}"
        # TODO: حفظ الملف فعلياً
        
        # إنشاء Sample
        sample = DatasetSample(
            dataset_id=dataset_id,
            sample_id=f"sample_{uuid.uuid4().hex[:12]}",
            file_path=file_path,
            split="train"  # افتراضي
        )
        
        db.add(sample)
        uploaded_files.append(file.filename)
    
    db.commit()
    
    return {
        "message": f"Uploaded {len(uploaded_files)} files successfully",
        "files": uploaded_files
    }


@router.post("/datasets/{dataset_id}/process")
async def process_dataset(
    dataset_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """معالجة مجموعة بيانات"""
    
    dataset = db.query(TrainingDataset).filter(TrainingDataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # معالجة في الخلفية
    background_tasks.add_task(process_dataset_task, dataset_id)
    
    return {"message": "Dataset processing started"}


# ========== AutoML APIs ==========

@router.post("/automl/experiments")
async def create_automl_experiment(
    experiment: AutoMLExperimentCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """إنشاء تجربة AutoML"""
    
    experiment_id = f"exp_{uuid.uuid4().hex[:12]}"
    
    db_experiment = AutoMLExperiment(
        experiment_id=experiment_id,
        name=experiment.name,
        model_type=ModelType[experiment.model_type.upper()],
        dataset_id=experiment.dataset_id,
        search_space=experiment.search_space,
        num_trials=experiment.num_trials,
        optimization_metric=experiment.optimization_metric,
        status=TrainingStatus.PENDING
    )
    
    db.add(db_experiment)
    db.commit()
    db.refresh(db_experiment)
    
    # بدء AutoML في الخلفية
    background_tasks.add_task(start_automl_experiment, db_experiment.id)
    
    return db_experiment


@router.get("/automl/experiments")
async def list_automl_experiments(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """قائمة تجارب AutoML"""
    
    experiments = db.query(AutoMLExperiment).order_by(AutoMLExperiment.created_at.desc()).offset(skip).limit(limit).all()
    
    return experiments


@router.get("/automl/experiments/{experiment_id}")
async def get_automl_experiment(experiment_id: str, db: Session = Depends(get_db)):
    """تفاصيل تجربة AutoML"""
    
    experiment = db.query(AutoMLExperiment).filter(AutoMLExperiment.experiment_id == experiment_id).first()
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    # جلب Trials
    trials = db.query(AutoMLTrial).filter(AutoMLTrial.experiment_id == experiment.id).order_by(AutoMLTrial.score.desc()).all()
    
    return {
        "experiment": experiment,
        "trials": trials
    }


# ========== Model Registry APIs ==========

@router.get("/models", response_model=List[ModelRegistryResponse])
async def list_models(
    model_type: Optional[str] = None,
    is_deployed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """قائمة النماذج المسجلة"""
    
    query = db.query(ModelRegistry).filter(ModelRegistry.is_active == True)
    
    if model_type:
        query = query.filter(ModelRegistry.model_type == ModelType[model_type.upper()])
    
    if is_deployed is not None:
        query = query.filter(ModelRegistry.is_deployed == is_deployed)
    
    models = query.order_by(ModelRegistry.created_at.desc()).offset(skip).limit(limit).all()
    
    return models


@router.get("/models/{model_id}")
async def get_model(model_id: str, db: Session = Depends(get_db)):
    """تفاصيل نموذج"""
    
    model = db.query(ModelRegistry).filter(ModelRegistry.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return model


@router.post("/models/{model_id}/deploy")
async def deploy_model(model_id: str, db: Session = Depends(get_db)):
    """نشر نموذج"""
    
    model = db.query(ModelRegistry).filter(ModelRegistry.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # TODO: نشر النموذج فعلياً
    model.is_deployed = True
    model.deployed_at = datetime.utcnow()
    model.deployment_url = f"https://api.example.com/models/{model_id}/predict"
    
    db.commit()
    
    return {"message": "Model deployed successfully", "url": model.deployment_url}


@router.post("/models/{model_id}/undeploy")
async def undeploy_model(model_id: str, db: Session = Depends(get_db)):
    """إلغاء نشر نموذج"""
    
    model = db.query(ModelRegistry).filter(ModelRegistry.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    model.is_deployed = False
    model.deployment_url = None
    
    db.commit()
    
    return {"message": "Model undeployed successfully"}


# ========== Statistics APIs ==========

@router.get("/statistics/overview")
async def get_training_statistics(db: Session = Depends(get_db)):
    """إحصائيات عامة لنظام التدريب"""
    
    total_jobs = db.query(TrainingJob).count()
    completed_jobs = db.query(TrainingJob).filter(TrainingJob.status == TrainingStatus.COMPLETED).count()
    running_jobs = db.query(TrainingJob).filter(TrainingJob.status == TrainingStatus.TRAINING).count()
    failed_jobs = db.query(TrainingJob).filter(TrainingJob.status == TrainingStatus.FAILED).count()
    
    total_datasets = db.query(TrainingDataset).count()
    total_samples = db.query(DatasetSample).count()
    
    total_models = db.query(ModelRegistry).filter(ModelRegistry.is_active == True).count()
    deployed_models = db.query(ModelRegistry).filter(ModelRegistry.is_deployed == True).count()
    
    return {
        "training_jobs": {
            "total": total_jobs,
            "completed": completed_jobs,
            "running": running_jobs,
            "failed": failed_jobs
        },
        "datasets": {
            "total": total_datasets,
            "total_samples": total_samples
        },
        "models": {
            "total": total_models,
            "deployed": deployed_models
        }
    }


# ========== Background Tasks ==========

async def start_training_job(job_id: int):
    """بدء وظيفة تدريب (مهمة خلفية)"""
    # TODO: تنفيذ التدريب الفعلي
    pass


async def process_dataset_task(dataset_id: int):
    """معالجة مجموعة بيانات (مهمة خلفية)"""
    # TODO: تنفيذ المعالجة الفعلية
    pass


async def start_automl_experiment(experiment_id: int):
    """بدء تجربة AutoML (مهمة خلفية)"""
    # TODO: تنفيذ AutoML الفعلي
    pass
