"""
Database migration and initialization scripts for the Admin Training Dashboard system.
Handles schema creation, data seeding, and migration operations.
"""

import os
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import hashlib
import json

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import alembic.config
from alembic import command
from alembic.script import ScriptDirectory
from alembic.runtime.migration import MigrationContext

from .models import (
    Base, User, Role, Plan, Dataset, File, TrainingJob, 
    ModelArtifact, AuditLog, SystemConfig,
    UserRole, PlanType, UserStatus, JobStatus
)

class DatabaseManager:
    """Manages database operations, migrations, and seeding"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(
            database_url,
            echo=False,
            poolclass=StaticPool if "sqlite" in database_url else None
        )
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def create_database(self):
        """Create all database tables"""
        print("Creating database tables...")
        Base.metadata.create_all(self.engine)
        print("✓ Database tables created successfully")
    
    def drop_database(self):
        """Drop all database tables (DANGEROUS!)"""
        print("WARNING: Dropping all database tables...")
        Base.metadata.drop_all(self.engine)
        print("✓ Database tables dropped")
    
    def seed_initial_data(self):
        """Seed database with initial data"""
        print("Seeding initial data...")
        
        with self.SessionLocal() as session:
            # Create roles
            self._seed_roles(session)
            
            # Create plans
            self._seed_plans(session)
            
            # Create admin user
            self._seed_admin_user(session)
            
            # Create system configuration
            self._seed_system_config(session)
            
            session.commit()
        
        print("✓ Initial data seeded successfully")
    
    def _seed_roles(self, session):
        """Seed role definitions"""
        roles_data = [
            {
                'name': UserRole.ADMIN.value,
                'display_name': 'Administrator',
                'description': 'Full system access with all permissions',
                'permissions': [
                    'user.create', 'user.read', 'user.update', 'user.delete',
                    'dataset.create', 'dataset.read', 'dataset.update', 'dataset.delete',
                    'file.upload', 'file.read', 'file.update', 'file.delete',
                    'training.create', 'training.read', 'training.update', 'training.delete',
                    'model.create', 'model.read', 'model.update', 'model.delete',
                    'system.config', 'audit.read', 'taxonomy.update'
                ]
            },
            {
                'name': UserRole.DOCTOR.value,
                'display_name': 'Doctor',
                'description': 'Medical professional with clinical data access',
                'permissions': [
                    'dataset.create', 'dataset.read', 'dataset.update',
                    'file.upload', 'file.read',
                    'training.create', 'training.read',
                    'model.read', 'inference.run'
                ]
            },
            {
                'name': UserRole.STUDENT.value,
                'display_name': 'Student',
                'description': 'Educational access with limited permissions',
                'permissions': [
                    'dataset.read', 'file.read',
                    'training.read', 'model.read',
                    'inference.run'
                ]
            },
            {
                'name': UserRole.USER.value,
                'display_name': 'General User',
                'description': 'Basic user with inference-only access',
                'permissions': [
                    'model.read', 'inference.run'
                ]
            }
        ]
        
        for role_data in roles_data:
            existing = session.query(Role).filter_by(name=role_data['name']).first()
            if not existing:
                role = Role(**role_data)
                session.add(role)
                print(f"  Created role: {role_data['name']}")
    
    def _seed_plans(self, session):
        """Seed subscription plan definitions"""
        plans_data = [
            {
                'name': PlanType.FREE.value,
                'display_name': 'Free Plan',
                'description': 'Basic access with limited quotas',
                'features_json': {
                    'max_datasets': 1,
                    'max_files_per_dataset': 100,
                    'max_file_size_mb': 10,
                    'max_training_jobs_per_month': 2,
                    'max_inference_requests_per_day': 100,
                    'gpu_hours_per_month': 1,
                    'storage_limit_gb': 1,
                    'support_level': 'community',
                    'features': ['basic_inference', 'public_datasets']
                },
                'price_monthly': 0.0,
                'price_yearly': 0.0
            },
            {
                'name': PlanType.BASIC.value,
                'display_name': 'Basic Plan',
                'description': 'Enhanced features for individual users',
                'features_json': {
                    'max_datasets': 5,
                    'max_files_per_dataset': 1000,
                    'max_file_size_mb': 100,
                    'max_training_jobs_per_month': 10,
                    'max_inference_requests_per_day': 1000,
                    'gpu_hours_per_month': 10,
                    'storage_limit_gb': 10,
                    'support_level': 'email',
                    'features': ['basic_inference', 'custom_datasets', 'basic_training']
                },
                'price_monthly': 29.99,
                'price_yearly': 299.99
            },
            {
                'name': PlanType.PRO.value,
                'display_name': 'Professional Plan',
                'description': 'Advanced features for professionals',
                'features_json': {
                    'max_datasets': 20,
                    'max_files_per_dataset': 10000,
                    'max_file_size_mb': 500,
                    'max_training_jobs_per_month': 50,
                    'max_inference_requests_per_day': 10000,
                    'gpu_hours_per_month': 100,
                    'storage_limit_gb': 100,
                    'support_level': 'priority',
                    'features': [
                        'advanced_inference', 'custom_datasets', 'advanced_training',
                        'model_fine_tuning', 'api_access', 'priority_support'
                    ]
                },
                'price_monthly': 99.99,
                'price_yearly': 999.99
            },
            {
                'name': PlanType.ENTERPRISE.value,
                'display_name': 'Enterprise Plan',
                'description': 'Unlimited access for organizations',
                'features_json': {
                    'max_datasets': -1,  # Unlimited
                    'max_files_per_dataset': -1,
                    'max_file_size_mb': -1,
                    'max_training_jobs_per_month': -1,
                    'max_inference_requests_per_day': -1,
                    'gpu_hours_per_month': -1,
                    'storage_limit_gb': -1,
                    'support_level': 'dedicated',
                    'features': [
                        'unlimited_access', 'custom_models', 'on_premise_deployment',
                        'dedicated_support', 'sla_guarantee', 'custom_integrations',
                        'advanced_analytics', 'white_label'
                    ]
                },
                'price_monthly': 499.99,
                'price_yearly': 4999.99
            }
        ]
        
        for plan_data in plans_data:
            existing = session.query(Plan).filter_by(name=plan_data['name']).first()
            if not existing:
                plan = Plan(**plan_data)
                session.add(plan)
                print(f"  Created plan: {plan_data['name']}")
    
    def _seed_admin_user(self, session):
        """Create default admin user"""
        admin_email = "admin@multimodal-comparator.com"
        existing = session.query(User).filter_by(email=admin_email).first()
        
        if not existing:
            # Create admin user with default password
            admin_password = "admin123"  # Should be changed on first login
            password_hash = hashlib.sha256(admin_password.encode()).hexdigest()
            
            admin_user = User(
                email=admin_email,
                username="admin",
                password_hash=password_hash,
                role=UserRole.ADMIN.value,
                plan=PlanType.ENTERPRISE.value,
                status=UserStatus.ACTIVE.value,
                first_name="System",
                last_name="Administrator",
                organization="Multimodal Comparator",
                mfa_enabled=False
            )
            session.add(admin_user)
            print(f"  Created admin user: {admin_email}")
            print(f"  Default password: {admin_password} (CHANGE IMMEDIATELY!)")
    
    def _seed_system_config(self, session):
        """Seed system configuration"""
        config_data = [
            {
                'key': 'taxonomy_version',
                'value': {'current': 1, 'auto_update': True},
                'description': 'Current taxonomy version and update settings',
                'is_public': True
            },
            {
                'key': 'file_upload_limits',
                'value': {
                    'max_file_size_mb': 1000,
                    'max_files_per_batch': 100,
                    'allowed_extensions': {
                        'images': ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'],
                        'text': ['.txt', '.json', '.csv', '.tsv'],
                        'audio': ['.wav', '.mp3', '.flac', '.ogg'],
                        'video': ['.mp4', '.avi', '.mov', '.wmv']
                    }
                },
                'description': 'File upload restrictions and allowed formats',
                'is_public': True
            },
            {
                'key': 'training_defaults',
                'value': {
                    'default_split': {'train': 0.8, 'val': 0.1, 'test': 0.1},
                    'default_model_types': {
                        'images': 'efficientnet_b0',
                        'text': 'bert_base',
                        'audio': 'wav2vec2',
                        'video': 'videomae'
                    },
                    'max_concurrent_jobs': 5,
                    'auto_cleanup_days': 30
                },
                'description': 'Default training configuration settings',
                'is_public': False
            },
            {
                'key': 'security_settings',
                'value': {
                    'jwt_expiry_hours': 24,
                    'refresh_token_expiry_days': 7,
                    'max_login_attempts': 5,
                    'lockout_duration_minutes': 15,
                    'require_mfa_admin': True,
                    'session_timeout_minutes': 60
                },
                'description': 'Security and authentication settings',
                'is_public': False
            },
            {
                'key': 'storage_settings',
                'value': {
                    'base_path': './training_data',
                    'backup_enabled': True,
                    'backup_retention_days': 90,
                    'compression_enabled': True,
                    'deduplication_enabled': True
                },
                'description': 'File storage and backup configuration',
                'is_public': False
            }
        ]
        
        for config in config_data:
            existing = session.query(SystemConfig).filter_by(key=config['key']).first()
            if not existing:
                system_config = SystemConfig(**config)
                session.add(system_config)
                print(f"  Created config: {config['key']}")
    
    def create_sample_data(self):
        """Create sample data for development/testing"""
        print("Creating sample data...")
        
        with self.SessionLocal() as session:
            # Create sample users
            sample_users = [
                {
                    'email': 'doctor@example.com',
                    'username': 'doctor_smith',
                    'password_hash': hashlib.sha256('password123'.encode()).hexdigest(),
                    'role': UserRole.DOCTOR.value,
                    'plan': PlanType.PRO.value,
                    'first_name': 'John',
                    'last_name': 'Smith',
                    'organization': 'General Hospital'
                },
                {
                    'email': 'student@example.com',
                    'username': 'student_jane',
                    'password_hash': hashlib.sha256('password123'.encode()).hexdigest(),
                    'role': UserRole.STUDENT.value,
                    'plan': PlanType.BASIC.value,
                    'first_name': 'Jane',
                    'last_name': 'Doe',
                    'organization': 'Medical University'
                }
            ]
            
            for user_data in sample_users:
                existing = session.query(User).filter_by(email=user_data['email']).first()
                if not existing:
                    user = User(**user_data)
                    session.add(user)
                    print(f"  Created sample user: {user_data['email']}")
            
            session.commit()
        
        print("✓ Sample data created")
    
    def get_migration_status(self) -> Dict:
        """Get current migration status"""
        try:
            alembic_cfg = alembic.config.Config("alembic.ini")
            script = ScriptDirectory.from_config(alembic_cfg)
            
            with self.engine.connect() as connection:
                context = MigrationContext.configure(connection)
                current_rev = context.get_current_revision()
                head_rev = script.get_current_head()
                
                return {
                    'current_revision': current_rev,
                    'head_revision': head_rev,
                    'up_to_date': current_rev == head_rev,
                    'pending_upgrades': script.get_revisions(current_rev, head_rev) if current_rev != head_rev else []
                }
        except Exception as e:
            return {'error': str(e)}
    
    def run_migrations(self, target: str = "head"):
        """Run database migrations"""
        try:
            alembic_cfg = alembic.config.Config("alembic.ini")
            command.upgrade(alembic_cfg, target)
            print(f"✓ Migrations completed to: {target}")
        except Exception as e:
            print(f"✗ Migration failed: {e}")
            raise
    
    def backup_database(self, backup_path: str):
        """Create database backup"""
        # Implementation depends on database type
        print(f"Creating database backup at: {backup_path}")
        # This would be implemented based on the specific database system
        pass
    
    def restore_database(self, backup_path: str):
        """Restore database from backup"""
        print(f"Restoring database from: {backup_path}")
        # This would be implemented based on the specific database system
        pass

def create_taxonomy_file():
    """Create initial taxonomy JSON file"""
    taxonomy_data = {
        "v": 1,
        "created_at": datetime.utcnow().isoformat(),
        "description": "Medical taxonomy for multimodal data classification",
        "groups": {
            "internal_organs": {
                "description": "Internal organs and systems",
                "labels": [
                    "heart", "lungs", "liver", "kidney", "brain", 
                    "pancreas", "stomach", "intestine", "spleen",
                    "gallbladder", "thyroid", "adrenal", "uterus", "ovary"
                ]
            },
            "external_body": {
                "description": "External body parts and features",
                "labels": [
                    "skin", "eye", "ear", "nose", "mouth", 
                    "hand", "foot", "hair", "nail", "teeth",
                    "face", "arm", "leg", "chest", "back"
                ]
            }
        },
        "metadata": {
            "total_labels": 29,
            "validation_rules": {
                "label_format": "lowercase_underscore",
                "max_label_length": 20,
                "reserved_words": ["test", "train", "val", "data"]
            }
        }
    }
    
    # Create taxonomy directory
    taxonomy_dir = Path("config")
    taxonomy_dir.mkdir(exist_ok=True)
    
    # Write taxonomy file
    taxonomy_file = taxonomy_dir / "taxonomy.json"
    with open(taxonomy_file, 'w') as f:
        json.dump(taxonomy_data, f, indent=2)
    
    print(f"✓ Created taxonomy file: {taxonomy_file}")
    return taxonomy_file

def create_directory_structure():
    """Create required directory structure"""
    print("Creating directory structure...")
    
    # Base directories
    directories = [
        "training_data",
        "models/trained",
        "logs/training",
        "config",
        "uploads/temp",
        "backups",
        "static",
        "templates"
    ]
    
    # Media type directories
    media_types = ["images", "text", "audio", "video"]
    splits = ["train", "val", "test"]
    groups = ["internal_organs", "external_body"]
    labels = [
        "heart", "lungs", "liver", "kidney", "brain", "pancreas",
        "stomach", "intestine", "skin", "eye", "ear", "nose", 
        "mouth", "hand", "foot"
    ]
    
    # Create base directories
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    # Create training data structure
    for media_type in media_types:
        for split in splits:
            for group in groups:
                for label in labels:
                    path = Path(f"training_data/{media_type}/{split}/{group}/{label}")
                    path.mkdir(parents=True, exist_ok=True)
    
    print("✓ Directory structure created")

def main():
    """Main initialization function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Database initialization and management')
    parser.add_argument('--database-url', default='sqlite:///./training_dashboard.db',
                       help='Database connection URL')
    parser.add_argument('--create-db', action='store_true',
                       help='Create database tables')
    parser.add_argument('--seed-data', action='store_true',
                       help='Seed initial data')
    parser.add_argument('--sample-data', action='store_true',
                       help='Create sample data')
    parser.add_argument('--create-dirs', action='store_true',
                       help='Create directory structure')
    parser.add_argument('--create-taxonomy', action='store_true',
                       help='Create taxonomy file')
    parser.add_argument('--all', action='store_true',
                       help='Perform all initialization steps')
    
    args = parser.parse_args()
    
    if args.all:
        args.create_dirs = True
        args.create_taxonomy = True
        args.create_db = True
        args.seed_data = True
        args.sample_data = True
    
    # Initialize database manager
    db_manager = DatabaseManager(args.database_url)
    
    try:
        if args.create_dirs:
            create_directory_structure()
        
        if args.create_taxonomy:
            create_taxonomy_file()
        
        if args.create_db:
            db_manager.create_database()
        
        if args.seed_data:
            db_manager.seed_initial_data()
        
        if args.sample_data:
            db_manager.create_sample_data()
        
        print("\n✅ Database initialization completed successfully!")
        
        # Show migration status
        status = db_manager.get_migration_status()
        if 'error' not in status:
            print(f"\nMigration Status:")
            print(f"  Current: {status.get('current_revision', 'None')}")
            print(f"  Head: {status.get('head_revision', 'None')}")
            print(f"  Up to date: {status.get('up_to_date', False)}")
        
    except Exception as e:
        print(f"\n❌ Initialization failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())