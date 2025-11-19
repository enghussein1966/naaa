"""
Database package for Multimodal Comparator
"""

# Database package initialization
from .models import *
from .config import get_database, initialize_database, get_db_session
from .migrations import DatabaseManager, create_taxonomy_file, create_directory_structure

__version__ = "1.0.0"
__all__ = [
    # Models
    'Base', 'User', 'Role', 'Plan', 'Dataset', 'File', 
    'TrainingJob', 'ModelArtifact', 'AuditLog', 'SystemConfig',
    
    # Enums
    'UserRole', 'PlanType', 'UserStatus', 'JobStatus', 
    'MediaType', 'TaxonomyGroup',
    
    # Configuration
    'get_database', 'initialize_database', 'get_db_session',
    
    # Migration utilities
    'DatabaseManager', 'create_taxonomy_file', 'create_directory_structure'
]
