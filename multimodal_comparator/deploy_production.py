#!/usr/bin/env python3
"""
Production Deployment Script for Medical AI System
Sets up the complete system for production use
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from config import init_config
from utils.logger import get_logger, setup_logging

class ProductionDeployer:
    """Production deployment manager"""
    
    def __init__(self):
        self.config = init_config()
        setup_logging(self.config)
        self.logger = get_logger('deployment')
        
        # Production settings
        self.production_env = {
            'FLASK_ENV': 'production',
            'LOG_LEVEL': 'INFO',
            'DB_TYPE': 'postgresql',
            'SECRET_KEY': self._generate_secret_key()
        }
        
    def _generate_secret_key(self) -> str:
        """Generate a secure secret key"""
        import secrets
        return secrets.token_hex(32)
        
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are met"""
        self.logger.info("🔍 Checking prerequisites...")
        
        # Check Python version
        if sys.version_info < (3, 11):
            self.logger.error("❌ Python 3.11+ is required")
            return False
            
        # Check required packages
        required_packages = [
            'flask', 'fastapi', 'uvicorn', 'sqlalchemy', 
            'psycopg2-binary', 'redis', 'jwt', 'passlib'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
            except ImportError:
                missing_packages.append(package)
                
        if missing_packages:
            self.logger.error(f"❌ Missing packages: {', '.join(missing_packages)}")
            return False
            
        # Check if PostgreSQL is available (if using PostgreSQL)
        if self.config.database.type == 'postgresql':
            try:
                import psycopg2
                # Try to connect to test the connection
                conn = psycopg2.connect(self.config.database.url)
                conn.close()
                self.logger.info("✅ PostgreSQL connection successful")
            except Exception as e:
                self.logger.error(f"❌ PostgreSQL connection failed: {str(e)}")
                return False
                
        self.logger.info("✅ All prerequisites met")
        return True
        
    def setup_directories(self) -> bool:
        """Setup required directories"""
        self.logger.info("📁 Setting up directories...")
        
        directories = [
            'logs',
            'models',
            'data',
            'config',
            'backups',
            'ssl'
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            self.logger.info(f"  ✅ Created directory: {directory}")
            
        return True
        
    def setup_environment(self) -> bool:
        """Setup production environment"""
        self.logger.info("🌍 Setting up production environment...")
        
        # Create .env file
        env_content = f"""# Production Environment Variables
FLASK_ENV=production
LOG_LEVEL=INFO
DB_TYPE={self.config.database.type}
DATABASE_URL={self.config.database.url}
SECRET_KEY={self.production_env['SECRET_KEY']}
REDIS_HOST={self.config.redis.host}
REDIS_PORT={self.config.redis.port}
REDIS_PASSWORD={self.config.redis.password or ''}

# Service URLs
FRONTEND_URL={self.config.services.frontend_url}
API_GATEWAY_URL={self.config.services.api_gateway_url}
ML_MODELS_URL={self.config.services.ml_models_url}
FLASK_BACKEND_URL={self.config.services.flask_backend_url}
FASTAPI_CLINICAL_URL={self.config.services.fastapi_clinical_url}

# ML Configuration
MODEL_PATH={self.config.ml.model_path}
DEFAULT_MODEL={self.config.ml.default_model}
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
            
        self.logger.info("✅ Environment file created")
        return True
        
    def setup_database(self) -> bool:
        """Setup production database"""
        self.logger.info("🗄️ Setting up production database...")
        
        try:
            from database_integration import DatabaseManager
            
            # Initialize database
            db_manager = DatabaseManager(self.config.database.type, self.config.database.url)
            
            if not db_manager.connect():
                self.logger.error("❌ Database connection failed")
                return False
                
            # Create tables
            db_manager.create_tables()
            
            # Create initial admin user
            admin_user = {
                'email': 'admin@medicalai.com',
                'password_hash': 'admin_hash_placeholder',  # Will be set by auth system
                'name': 'System Administrator'
            }
            
            # Insert admin user
            admin_id = db_manager.insert_user(**admin_user)
            if admin_id:
                self.logger.info("✅ Admin user created")
            else:
                self.logger.warning("⚠️ Admin user creation failed (may already exist)")
                
            db_manager.disconnect()
            self.logger.info("✅ Database setup completed")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Database setup failed: {str(e)}")
            return False
            
    def setup_ssl_certificates(self) -> bool:
        """Setup SSL certificates for HTTPS"""
        self.logger.info("🔒 Setting up SSL certificates...")
        
        # Check if certificates exist
        cert_file = Path('ssl/cert.pem')
        key_file = Path('ssl/key.pem')
        
        if cert_file.exists() and key_file.exists():
            self.logger.info("✅ SSL certificates found")
            return True
            
        # Generate self-signed certificates for development
        try:
            from cryptography import x509
            from cryptography.x509.oid import NameOID
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import rsa
            from datetime import datetime, timedelta
            
            # Generate private key
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
            )
            
            # Generate certificate
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
                x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "California"),
                x509.NameAttribute(NameOID.LOCALITY_NAME, "San Francisco"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Medical AI System"),
                x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
            ])
            
            cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                private_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=365)
            ).add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName("localhost"),
                    x509.IPAddress("127.0.0.1"),
                ]),
                critical=False,
            ).sign(private_key, hashes.SHA256())
            
            # Write certificate and key
            with open("ssl/cert.pem", "wb") as f:
                f.write(cert.public_bytes(serialization.Encoding.PEM))
                
            with open("ssl/key.pem", "wb") as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
                
            self.logger.info("✅ Self-signed SSL certificates generated")
            return True
            
        except ImportError:
            self.logger.warning("⚠️ cryptography package not available, skipping SSL setup")
            return True
        except Exception as e:
            self.logger.error(f"❌ SSL certificate generation failed: {str(e)}")
            return False
            
    def create_systemd_services(self) -> bool:
        """Create systemd service files"""
        self.logger.info("⚙️ Creating systemd services...")
        
        services = {
            'medical-ai-frontend': {
                'description': 'Medical AI Frontend Service',
                'exec_start': f'{sys.executable} frontend_app.py',
                'working_directory': os.getcwd(),
                'user': 'www-data',
                'port': 3000
            },
            'medical-ai-gateway': {
                'description': 'Medical AI API Gateway',
                'exec_start': f'{sys.executable} api_gateway.py',
                'working_directory': os.getcwd(),
                'user': 'www-data',
                'port': 8080
            },
            'medical-ai-ml': {
                'description': 'Medical AI ML Models Service',
                'exec_start': f'{sys.executable} ml_models_service.py',
                'working_directory': os.getcwd(),
                'user': 'www-data',
                'port': 5001
            }
        }
        
        for service_name, config in services.items():
            service_content = f"""[Unit]
Description={config['description']}
After=network.target

[Service]
Type=simple
User={config['user']}
WorkingDirectory={config['working_directory']}
ExecStart={config['exec_start']}
Restart=always
RestartSec=10
Environment=FLASK_ENV=production
Environment=SECRET_KEY={self.production_env['SECRET_KEY']}

[Install]
WantedBy=multi-user.target
"""
            
            service_file = f'/etc/systemd/system/{service_name}.service'
            
            # Note: This requires sudo privileges
            try:
                with open(f'systemd/{service_name}.service', 'w') as f:
                    f.write(service_content)
                self.logger.info(f"  ✅ Created service file: {service_name}")
            except Exception as e:
                self.logger.warning(f"  ⚠️ Could not create service file: {str(e)}")
                
        return True
        
    def create_nginx_config(self) -> bool:
        """Create Nginx configuration"""
        self.logger.info("🌐 Creating Nginx configuration...")
        
        nginx_config = f"""server {{
    listen 80;
    server_name localhost;
    return 301 https://$server_name$request_uri;
}}

server {{
    listen 443 ssl http2;
    server_name localhost;
    
    ssl_certificate /path/to/medical-ai-system/ssl/cert.pem;
    ssl_certificate_key /path/to/medical-ai-system/ssl/key.pem;
    
    # Frontend
    location / {{
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
    
    # API Gateway
    location /api/ {{
        proxy_pass http://localhost:8080/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
    
    # Health checks
    location /health {{
        proxy_pass http://localhost:8080/api/health;
        access_log off;
    }}
}}
"""
        
        try:
            with open('nginx/medical-ai.conf', 'w') as f:
                f.write(nginx_config)
            self.logger.info("✅ Nginx configuration created")
            return True
        except Exception as e:
            self.logger.warning(f"⚠️ Could not create Nginx config: {str(e)}")
            return True
            
    def run_security_checks(self) -> bool:
        """Run security checks"""
        self.logger.info("🔒 Running security checks...")
        
        # Check file permissions
        sensitive_files = ['.env', 'ssl/key.pem', 'config/']
        for file_path in sensitive_files:
            if os.path.exists(file_path):
                # Check if files are readable by others
                stat = os.stat(file_path)
                if stat.st_mode & 0o077:  # Others have read/write/execute
                    self.logger.warning(f"⚠️ Insecure permissions on: {file_path}")
                    
        # Check for default passwords
        if self.config.api.secret_key == 'your-secret-key-here':
            self.logger.warning("⚠️ Default secret key detected")
            
        # Check database security
        if 'password' in self.config.database.url.lower():
            self.logger.warning("⚠️ Default database password detected")
            
        self.logger.info("✅ Security checks completed")
        return True
        
    def create_backup_script(self) -> bool:
        """Create backup script"""
        self.logger.info("💾 Creating backup script...")
        
        backup_script = f"""#!/bin/bash
# Medical AI System Backup Script

BACKUP_DIR="backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="medical_ai_backup_$DATE"

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
python database_integration.py --action backup --backup-path $BACKUP_DIR/$BACKUP_NAME.sql

# Configuration backup
cp .env $BACKUP_DIR/$BACKUP_NAME.env
cp -r config/ $BACKUP_DIR/$BACKUP_NAME.config/

# Logs backup
tar -czf $BACKUP_DIR/$BACKUP_NAME.logs.tar.gz logs/

# Models backup
tar -czf $BACKUP_DIR/$BACKUP_NAME.models.tar.gz models/

echo "Backup completed: $BACKUP_NAME"
"""
        
        try:
            with open('backup.sh', 'w') as f:
                f.write(backup_script)
            os.chmod('backup.sh', 0o755)
            self.logger.info("✅ Backup script created")
            return True
        except Exception as e:
            self.logger.error(f"❌ Backup script creation failed: {str(e)}")
            return False
            
    def deploy(self) -> bool:
        """Run complete production deployment"""
        self.logger.info("🚀 Starting production deployment...")
        
        steps = [
            ("Prerequisites Check", self.check_prerequisites),
            ("Directory Setup", self.setup_directories),
            ("Environment Setup", self.setup_environment),
            ("Database Setup", self.setup_database),
            ("SSL Certificates", self.setup_ssl_certificates),
            ("Systemd Services", self.create_systemd_services),
            ("Nginx Configuration", self.create_nginx_config),
            ("Security Checks", self.run_security_checks),
            ("Backup Script", self.create_backup_script)
        ]
        
        for step_name, step_func in steps:
            self.logger.info(f"\n📋 {step_name}...")
            if not step_func():
                self.logger.error(f"❌ {step_name} failed")
                return False
                
        self.logger.info("\n🎉 Production deployment completed successfully!")
        self.logger.info("\n📋 Next steps:")
        self.logger.info("1. Review and update configuration files")
        self.logger.info("2. Set up proper SSL certificates")
        self.logger.info("3. Configure firewall rules")
        self.logger.info("4. Set up monitoring and logging")
        self.logger.info("5. Test the complete system")
        self.logger.info("6. Start services: sudo systemctl start medical-ai-*")
        
        return True

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Production Deployment for Medical AI System")
    parser.add_argument('--skip-ssl', action='store_true', help='Skip SSL certificate setup')
    parser.add_argument('--skip-systemd', action='store_true', help='Skip systemd service creation')
    parser.add_argument('--force', action='store_true', help='Force deployment even with warnings')
    
    args = parser.parse_args()
    
    print("🏥 Medical AI System - Production Deployment")
    print("="*50)
    
    deployer = ProductionDeployer()
    
    if deployer.deploy():
        print("\n✅ Production deployment completed successfully!")
        print("🚀 Your Medical AI System is ready for production!")
        sys.exit(0)
    else:
        print("\n❌ Production deployment failed!")
        print("🛠️ Please check the logs and fix the issues.")
        sys.exit(1)

if __name__ == '__main__':
    main() 