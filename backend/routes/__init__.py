"""
Routes layer for Medical AI System
"""
from . import ai_analysis_routes
from . import user_routes
from . import medical_records_routes
from . import respiratory_device_routes
from . import advanced_ai_routes
from . import medical_imaging_apis
from . import lab_analysis_apis
from . import biosignals_apis
from . import nlp_medical_apis

__all__ = [
    'ai_analysis_routes',
    'user_routes',
    'medical_records_routes',
    'respiratory_device_routes',
    'advanced_ai_routes',
    'medical_imaging_apis',
    'lab_analysis_apis',
    'biosignals_apis',
    'nlp_medical_apis'
]
