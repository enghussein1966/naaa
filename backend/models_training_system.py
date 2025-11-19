"""
نماذج قاعدة البيانات لنظام التدريب التلقائي
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from database import Base


class TrainingStatus(enum.Enum):
    """حالات التدريب"""
    PENDING = "pending"
    PREPARING = "preparing"
    TRAINING = "training"
    VALIDATING = "validating"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ModelType(enum.Enum):
    """أنواع النماذج"""
    XRAY_CLASSIFICATION = "xray_classification"
    MRI_SEGMENTATION = "mri_segmentation"
    CT_DETECTION = "ct_detection"
    ECG_CLASSIFICATION = "ecg_classification"
    LAB_PREDICTION = "lab_prediction"
    NLP_NER = "nlp_ner"
    CUSTOM = "custom"


# ========== جداول نظام التدريب ==========

class TrainingJob(Base):
    """وظائف التدريب"""
    __tablename__ = "training_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # نوع النموذج
    model_type = Column(SQLEnum(ModelType), nullable=False)
    model_architecture = Column(String(100))  # ResNet50, UNet, LSTM, etc.
    
    # الحالة
    status = Column(SQLEnum(TrainingStatus), default=TrainingStatus.PENDING)
    progress = Column(Float, default=0.0)  # 0-100%
    
    # المعاملات
    hyperparameters = Column(JSON)  # learning_rate, batch_size, epochs, etc.
    
    # البيانات
    dataset_id = Column(Integer, ForeignKey("training_datasets.id"))
    train_size = Column(Integer)  # عدد عينات التدريب
    val_size = Column(Integer)  # عدد عينات التحقق
    test_size = Column(Integer)  # عدد عينات الاختبار
    
    # النتائج
    best_accuracy = Column(Float)
    best_loss = Column(Float)
    final_metrics = Column(JSON)  # precision, recall, f1, etc.
    
    # الأوقات
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    estimated_time = Column(Integer)  # بالثواني
    
    # الموارد
    gpu_used = Column(String(50))
    memory_used = Column(Integer)  # MB
    
    # المستخدم
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    dataset = relationship("TrainingDataset", back_populates="jobs")
    epochs = relationship("TrainingEpoch", back_populates="job", cascade="all, delete-orphan")
    checkpoints = relationship("ModelCheckpoint", back_populates="job", cascade="all, delete-orphan")
    logs = relationship("TrainingLog", back_populates="job", cascade="all, delete-orphan")


class TrainingDataset(Base):
    """مجموعات بيانات التدريب"""
    __tablename__ = "training_datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # النوع
    data_type = Column(String(50))  # images, signals, text, lab_data
    format = Column(String(50))  # DICOM, PNG, CSV, JSON
    
    # الإحصائيات
    total_samples = Column(Integer)
    num_classes = Column(Integer)
    class_distribution = Column(JSON)  # {"class1": 100, "class2": 200}
    
    # المسارات
    storage_path = Column(String(500))
    metadata_path = Column(String(500))
    
    # الحالة
    is_processed = Column(Boolean, default=False)
    is_augmented = Column(Boolean, default=False)
    
    # المعلومات
    size_mb = Column(Float)
    source = Column(String(200))  # public, custom, uploaded
    version = Column(String(50))
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    jobs = relationship("TrainingJob", back_populates="dataset")
    samples = relationship("DatasetSample", back_populates="dataset", cascade="all, delete-orphan")


class DatasetSample(Base):
    """عينات البيانات"""
    __tablename__ = "dataset_samples"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("training_datasets.id"))
    
    # المعلومات
    sample_id = Column(String(100), unique=True, index=True)
    file_path = Column(String(500))
    label = Column(String(100))
    split = Column(String(20))  # train, val, test
    
    # البيانات الوصفية
    metadata = Column(JSON)
    
    # الحالة
    is_valid = Column(Boolean, default=True)
    is_augmented = Column(Boolean, default=False)
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # العلاقات
    dataset = relationship("TrainingDataset", back_populates="samples")


class TrainingEpoch(Base):
    """حقب التدريب"""
    __tablename__ = "training_epochs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("training_jobs.id"))
    
    # المعلومات
    epoch_number = Column(Integer, nullable=False)
    
    # المقاييس - التدريب
    train_loss = Column(Float)
    train_accuracy = Column(Float)
    train_metrics = Column(JSON)
    
    # المقاييس - التحقق
    val_loss = Column(Float)
    val_accuracy = Column(Float)
    val_metrics = Column(JSON)
    
    # الوقت
    duration_seconds = Column(Float)
    samples_per_second = Column(Float)
    
    # معدل التعلم
    learning_rate = Column(Float)
    
    # التواريخ
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # العلاقات
    job = relationship("TrainingJob", back_populates="epochs")


class ModelCheckpoint(Base):
    """نقاط حفظ النموذج"""
    __tablename__ = "model_checkpoints"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("training_jobs.id"))
    
    # المعلومات
    checkpoint_name = Column(String(200))
    epoch = Column(Integer)
    
    # المقاييس
    accuracy = Column(Float)
    loss = Column(Float)
    metrics = Column(JSON)
    
    # الملف
    file_path = Column(String(500))
    file_size_mb = Column(Float)
    
    # الحالة
    is_best = Column(Boolean, default=False)
    is_final = Column(Boolean, default=False)
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # العلاقات
    job = relationship("TrainingJob", back_populates="checkpoints")


class TrainingLog(Base):
    """سجلات التدريب"""
    __tablename__ = "training_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("training_jobs.id"))
    
    # المعلومات
    level = Column(String(20))  # INFO, WARNING, ERROR
    message = Column(Text)
    details = Column(JSON)
    
    # التاريخ
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # العلاقات
    job = relationship("TrainingJob", back_populates="logs")


class AutoMLExperiment(Base):
    """تجارب AutoML"""
    __tablename__ = "automl_experiments"
    
    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(String(100), unique=True, index=True)
    name = Column(String(200))
    
    # الإعدادات
    model_type = Column(SQLEnum(ModelType))
    dataset_id = Column(Integer, ForeignKey("training_datasets.id"))
    
    # البحث
    search_space = Column(JSON)  # hyperparameter search space
    num_trials = Column(Integer)
    optimization_metric = Column(String(50))  # accuracy, f1, loss
    
    # الحالة
    status = Column(SQLEnum(TrainingStatus), default=TrainingStatus.PENDING)
    trials_completed = Column(Integer, default=0)
    
    # أفضل نتيجة
    best_trial_id = Column(Integer)
    best_score = Column(Float)
    best_hyperparameters = Column(JSON)
    
    # الأوقات
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # المستخدم
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    trials = relationship("AutoMLTrial", back_populates="experiment", cascade="all, delete-orphan")


class AutoMLTrial(Base):
    """محاولات AutoML"""
    __tablename__ = "automl_trials"
    
    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(Integer, ForeignKey("automl_experiments.id"))
    trial_number = Column(Integer)
    
    # المعاملات
    hyperparameters = Column(JSON)
    
    # النتائج
    score = Column(Float)
    metrics = Column(JSON)
    
    # الحالة
    status = Column(String(50))  # completed, failed, pruned
    
    # الوقت
    duration_seconds = Column(Float)
    
    # التواريخ
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # العلاقات
    experiment = relationship("AutoMLExperiment", back_populates="trials")


class ModelRegistry(Base):
    """سجل النماذج المدربة"""
    __tablename__ = "model_registry"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(String(100), unique=True, index=True)
    name = Column(String(200), nullable=False)
    version = Column(String(50), nullable=False)
    
    # النوع
    model_type = Column(SQLEnum(ModelType))
    architecture = Column(String(100))
    framework = Column(String(50))  # pytorch, tensorflow, sklearn
    
    # الملف
    file_path = Column(String(500))
    file_size_mb = Column(Float)
    
    # المقاييس
    accuracy = Column(Float)
    metrics = Column(JSON)
    
    # التدريب
    training_job_id = Column(Integer, ForeignKey("training_jobs.id"))
    trained_on_dataset = Column(String(200))
    training_duration_hours = Column(Float)
    
    # الحالة
    is_active = Column(Boolean, default=True)
    is_deployed = Column(Boolean, default=False)
    deployment_url = Column(String(500))
    
    # الاستخدام
    inference_count = Column(Integer, default=0)
    avg_inference_time_ms = Column(Float)
    
    # المستخدم
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deployed_at = Column(DateTime)


class DataAugmentation(Base):
    """إعدادات تكبير البيانات"""
    __tablename__ = "data_augmentations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200))
    data_type = Column(String(50))  # images, signals, text
    
    # الإعدادات
    augmentation_config = Column(JSON)  # rotation, flip, noise, etc.
    
    # الحالة
    is_active = Column(Boolean, default=True)
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class TrainingSchedule(Base):
    """جدولة التدريب التلقائي"""
    __tablename__ = "training_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200))
    description = Column(Text)
    
    # الإعدادات
    model_type = Column(SQLEnum(ModelType))
    dataset_id = Column(Integer, ForeignKey("training_datasets.id"))
    hyperparameters = Column(JSON)
    
    # الجدولة
    schedule_type = Column(String(50))  # daily, weekly, monthly, on_data_update
    cron_expression = Column(String(100))
    
    # الحالة
    is_active = Column(Boolean, default=True)
    last_run_at = Column(DateTime)
    next_run_at = Column(DateTime)
    
    # المستخدم
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # التواريخ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
