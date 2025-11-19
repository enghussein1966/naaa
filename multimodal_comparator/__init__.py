"""
Brain AI Models - حزمة شاملة لتحليل الدماغ بالذكاء الاصطناعي
============================================================

هذه الحزمة توفر أدوات متقدمة لتحليل بيانات الدماغ باستخدام الذكاء الاصطناعي
تشمل: EEG, fMRI, MRI analysis, disease prediction, brain decoding

المؤلف: فريق تطوير الذكاء الاصطناعي العصبي
الإصدار: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Brain AI Research Team"
__email__ = "brain-ai@research.com"

# استيراد الوحدات الرئيسية
from .common import (
    EEGDataLoader, fMRIDataLoader, ClinicalDataLoader,
    EEGPreprocessor, fMRIPreprocessor, ClinicalPreprocessor,
    BrainMetrics, ModelSaver, EarlyStopping, LearningRateScheduler
)
from .feature_extraction import (
    EEGFeatureExtractor, fMRIFeatureExtractor, BrainFeatureVisualizer,
    extract_eeg_features_from_file, extract_fmri_features_from_file,
    create_eeg_feature_dataframe, create_fmri_feature_dataframe,
    create_feature_report
)
from .eeg_classifier import (
    EEGLSTMModel, EEGCNNModel, EEGTransformerModel,
    EmotionClassifier, SeizureDetector, EEGTrainer
)
from .fmri_segmenter import (
    UNetSegmenter, UNetConfig, ResNetSegmenter, ResNetConfig,
    LesionDetector, LesionDetectorConfig, VoxelCorrelationAnalyzer, fMRITrainer
)
from .disease_predictor import (
    AlzheimerPredictor, AlzheimerPredictorConfig
)

__all__ = [
    '__version__',
    '__author__',
    '__email__',
    # Common utilities
    'EEGDataLoader',
    'fMRIDataLoader', 
    'ClinicalDataLoader',
    'EEGPreprocessor',
    'fMRIPreprocessor',
    'ClinicalPreprocessor',
    'BrainMetrics',
    'ModelSaver',
    'EarlyStopping',
    'LearningRateScheduler',
    # Feature extraction
    'EEGFeatureExtractor',
    'fMRIFeatureExtractor',
    'BrainFeatureVisualizer',
    'extract_eeg_features_from_file',
    'extract_fmri_features_from_file',
    'create_eeg_feature_dataframe',
    'create_fmri_feature_dataframe',
    'create_feature_report',
    # EEG Classifiers
    'EEGLSTMModel',
    'EEGCNNModel',
    'EEGTransformerModel',
    'EmotionClassifier',
    'SeizureDetector',
    'EEGTrainer',
    # fMRI Segmentation
    'UNetSegmenter',
    'UNetConfig',
    'ResNetSegmenter',
    'ResNetConfig',
    'LesionDetector',
    'LesionDetectorConfig',
    'VoxelCorrelationAnalyzer',
    'fMRITrainer',
    # Disease Prediction
    'AlzheimerPredictor',
    'AlzheimerPredictorConfig'
] 