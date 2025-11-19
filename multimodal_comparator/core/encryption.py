"""
Enterprise Encryption and Data Protection Module

Provides comprehensive encryption services for:
- Data at rest encryption
- Sensitive field encryption
- Key management and rotation
- Secure secret storage
"""

import os
import base64
import secrets
import hashlib
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import json
import logging

logger = logging.getLogger(__name__)

class EncryptionConfig:
    """Configuration for encryption services"""
    
    def __init__(self):
        # Key derivation settings
        self.pbkdf2_iterations = 100000
        self.salt_length = 32
        self.key_length = 32
        
        # Key rotation settings
        self.key_rotation_days = 90
        self.max_key_age_days = 180
        
        # Encryption algorithms
        self.symmetric_algorithm = "AES-256-GCM"
        self.hash_algorithm = "SHA-256"
        
        # Field encryption settings
        self.encrypted_fields = {
            'password', 'ssn', 'medical_id', 'phone', 'address',
            'credit_card', 'bank_account', 'api_key', 'secret'
        }

class KeyManager:
    """Manages encryption keys with rotation support"""
    
    def __init__(self, config: EncryptionConfig):
        self.config = config
        self.keys: Dict[str, Dict[str, Any]] = {}
        self.current_key_id: Optional[str] = None
        self._load_keys()
    
    def _load_keys(self):
        """Load existing keys from secure storage"""
        try:
            keys_file = os.path.join(os.getcwd(), '.keys', 'encryption_keys.json')
            if os.path.exists(keys_file):
                with open(keys_file, 'r') as f:
                    key_data = json.load(f)
                    self.keys = key_data.get('keys', {})
                    self.current_key_id = key_data.get('current_key_id')
        except Exception as e:
            logger.warning(f"Could not load existing keys: {e}")
            self._generate_master_key()
    
    def _generate_master_key(self) -> str:
        """Generate a new master encryption key"""
        key_id = secrets.token_hex(16)
        key = Fernet.generate_key()
        
        key_info = {
            'key': key.decode('utf-8'),
            'created_at': datetime.utcnow().isoformat(),
            'algorithm': self.config.symmetric_algorithm,
            'active': True
        }
        
        self.keys[key_id] = key_info
        self.current_key_id = key_id
        self._save_keys()
        
        logger.info(f"Generated new master key: {key_id}")
        return key_id
    
    def _save_keys(self):
        """Save keys to secure storage"""
        try:
            keys_dir = os.path.join(os.getcwd(), '.keys')
            os.makedirs(keys_dir, exist_ok=True)
            
            keys_file = os.path.join(keys_dir, 'encryption_keys.json')
            key_data = {
                'keys': self.keys,
                'current_key_id': self.current_key_id,
                'updated_at': datetime.utcnow().isoformat()
            }
            
            with open(keys_file, 'w') as f:
                json.dump(key_data, f, indent=2)
                
            # Set restrictive permissions
            os.chmod(keys_file, 0o600)
            
        except Exception as e:
            logger.error(f"Failed to save keys: {e}")
            raise
    
    def get_current_key(self) -> Tuple[str, bytes]:
        """Get the current active encryption key"""
        if not self.current_key_id or self.current_key_id not in self.keys:
            self.current_key_id = self._generate_master_key()
        
        key_info = self.keys[self.current_key_id]
        key_bytes = key_info['key'].encode('utf-8')
        return self.current_key_id, key_bytes
    
    def get_key(self, key_id: str) -> Optional[bytes]:
        """Get a specific key by ID"""
        if key_id in self.keys:
            return self.keys[key_id]['key'].encode('utf-8')
        return None
    
    def rotate_keys(self) -> str:
        """Rotate to a new encryption key"""
        # Mark current key as inactive
        if self.current_key_id and self.current_key_id in self.keys:
            self.keys[self.current_key_id]['active'] = False
            self.keys[self.current_key_id]['rotated_at'] = datetime.utcnow().isoformat()
        
        # Generate new key
        new_key_id = self._generate_master_key()
        logger.info(f"Key rotation completed. New key ID: {new_key_id}")
        
        return new_key_id
    
    def should_rotate_key(self) -> bool:
        """Check if key rotation is needed"""
        if not self.current_key_id or self.current_key_id not in self.keys:
            return True
        
        key_info = self.keys[self.current_key_id]
        created_at = datetime.fromisoformat(key_info['created_at'])
        age_days = (datetime.utcnow() - created_at).days
        
        return age_days >= self.config.key_rotation_days

class DataEncryption:
    """Handles data encryption and decryption operations"""
    
    def __init__(self, config: EncryptionConfig):
        self.config = config
        self.key_manager = KeyManager(config)
        self._fernet_cache: Dict[str, Fernet] = {}
    
    def _get_fernet(self, key_id: str) -> Fernet:
        """Get Fernet instance for a specific key"""
        if key_id not in self._fernet_cache:
            key = self.key_manager.get_key(key_id)
            if not key:
                raise ValueError(f"Key not found: {key_id}")
            self._fernet_cache[key_id] = Fernet(key)
        return self._fernet_cache[key_id]
    
    def encrypt_data(self, data: str, key_id: Optional[str] = None) -> Dict[str, str]:
        """Encrypt sensitive data"""
        if key_id is None:
            key_id, _ = self.key_manager.get_current_key()
        
        try:
            fernet = self._get_fernet(key_id)
            encrypted_bytes = fernet.encrypt(data.encode('utf-8'))
            encrypted_b64 = base64.b64encode(encrypted_bytes).decode('utf-8')
            
            return {
                'data': encrypted_b64,
                'key_id': key_id,
                'algorithm': self.config.symmetric_algorithm,
                'encrypted_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: Dict[str, str]) -> str:
        """Decrypt sensitive data"""
        try:
            key_id = encrypted_data['key_id']
            encrypted_b64 = encrypted_data['data']
            
            fernet = self._get_fernet(key_id)
            encrypted_bytes = base64.b64decode(encrypted_b64.encode('utf-8'))
            decrypted_bytes = fernet.decrypt(encrypted_bytes)
            
            return decrypted_bytes.decode('utf-8')
            
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_field(self, field_name: str, value: str) -> Dict[str, str]:
        """Encrypt a specific field if it's marked as sensitive"""
        if field_name.lower() in self.config.encrypted_fields:
            return self.encrypt_data(value)
        return {'data': value, 'encrypted': False}
    
    def decrypt_field(self, field_data: Dict[str, str]) -> str:
        """Decrypt a field if it was encrypted"""
        if field_data.get('encrypted', True) and 'key_id' in field_data:
            return self.decrypt_data(field_data)
        return field_data.get('data', '')
    
    def encrypt_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """Encrypt sensitive fields in a document"""
        encrypted_doc = document.copy()
        
        for field_name, value in document.items():
            if isinstance(value, str) and field_name.lower() in self.config.encrypted_fields:
                encrypted_doc[field_name] = self.encrypt_field(field_name, value)
        
        return encrypted_doc
    
    def decrypt_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """Decrypt sensitive fields in a document"""
        decrypted_doc = document.copy()
        
        for field_name, value in document.items():
            if isinstance(value, dict) and value.get('encrypted', True):
                decrypted_doc[field_name] = self.decrypt_field(value)
        
        return decrypted_doc

class SecretManager:
    """Manages application secrets and environment variables"""
    
    def __init__(self, config: EncryptionConfig):
        self.config = config
        self.encryption = DataEncryption(config)
        self.secrets_cache: Dict[str, str] = {}
        self._load_secrets()
    
    def _load_secrets(self):
        """Load encrypted secrets from storage"""
        try:
            secrets_file = os.path.join(os.getcwd(), '.secrets', 'app_secrets.json')
            if os.path.exists(secrets_file):
                with open(secrets_file, 'r') as f:
                    encrypted_secrets = json.load(f)
                    for key, encrypted_data in encrypted_secrets.items():
                        try:
                            self.secrets_cache[key] = self.encryption.decrypt_data(encrypted_data)
                        except Exception as e:
                            logger.warning(f"Could not decrypt secret {key}: {e}")
        except Exception as e:
            logger.warning(f"Could not load secrets: {e}")
    
    def store_secret(self, key: str, value: str):
        """Store a secret securely"""
        try:
            encrypted_data = self.encryption.encrypt_data(value)
            
            # Update cache
            self.secrets_cache[key] = value
            
            # Save to file
            secrets_dir = os.path.join(os.getcwd(), '.secrets')
            os.makedirs(secrets_dir, exist_ok=True)
            
            secrets_file = os.path.join(secrets_dir, 'app_secrets.json')
            
            # Load existing secrets
            encrypted_secrets = {}
            if os.path.exists(secrets_file):
                with open(secrets_file, 'r') as f:
                    encrypted_secrets = json.load(f)
            
            # Add new secret
            encrypted_secrets[key] = encrypted_data
            
            # Save updated secrets
            with open(secrets_file, 'w') as f:
                json.dump(encrypted_secrets, f, indent=2)
            
            os.chmod(secrets_file, 0o600)
            
            logger.info(f"Secret stored: {key}")
            
        except Exception as e:
            logger.error(f"Failed to store secret {key}: {e}")
            raise
    
    def get_secret(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Retrieve a secret"""
        return self.secrets_cache.get(key, default)
    
    def delete_secret(self, key: str):
        """Delete a secret"""
        if key in self.secrets_cache:
            del self.secrets_cache[key]
            
            # Update file
            try:
                secrets_file = os.path.join(os.getcwd(), '.secrets', 'app_secrets.json')
                if os.path.exists(secrets_file):
                    with open(secrets_file, 'r') as f:
                        encrypted_secrets = json.load(f)
                    
                    if key in encrypted_secrets:
                        del encrypted_secrets[key]
                        
                        with open(secrets_file, 'w') as f:
                            json.dump(encrypted_secrets, f, indent=2)
                
                logger.info(f"Secret deleted: {key}")
                
            except Exception as e:
                logger.error(f"Failed to delete secret {key}: {e}")

class EncryptionService:
    """Main encryption service for the application"""
    
    def __init__(self):
        self.config = EncryptionConfig()
        self.data_encryption = DataEncryption(self.config)
        self.secret_manager = SecretManager(self.config)
        
        # Initialize essential secrets
        self._init_secrets()
    
    def _init_secrets(self):
        """Initialize essential application secrets"""
        essential_secrets = {
            'jwt_secret': os.getenv('JWT_SECRET', secrets.token_urlsafe(64)),
            'session_secret': os.getenv('SESSION_SECRET', secrets.token_urlsafe(32)),
            'api_encryption_key': os.getenv('API_ENCRYPTION_KEY', secrets.token_urlsafe(32)),
            'database_encryption_key': os.getenv('DATABASE_ENCRYPTION_KEY', secrets.token_urlsafe(32))
        }
        
        for key, value in essential_secrets.items():
            if not self.secret_manager.get_secret(key):
                self.secret_manager.store_secret(key, value)
    
    def encrypt_sensitive_data(self, data: str) -> Dict[str, str]:
        """Encrypt sensitive data"""
        return self.data_encryption.encrypt_data(data)
    
    def decrypt_sensitive_data(self, encrypted_data: Dict[str, str]) -> str:
        """Decrypt sensitive data"""
        return self.data_encryption.decrypt_data(encrypted_data)
    
    def encrypt_user_document(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Encrypt sensitive fields in user documents"""
        return self.data_encryption.encrypt_document(user_data)
    
    def decrypt_user_document(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Decrypt sensitive fields in user documents"""
        return self.data_encryption.decrypt_document(user_data)
    
    def get_application_secret(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get application secret"""
        return self.secret_manager.get_secret(key, default)
    
    def rotate_encryption_keys(self) -> bool:
        """Rotate encryption keys if needed"""
        if self.data_encryption.key_manager.should_rotate_key():
            try:
                new_key_id = self.data_encryption.key_manager.rotate_keys()
                logger.info(f"Encryption keys rotated successfully: {new_key_id}")
                return True
            except Exception as e:
                logger.error(f"Key rotation failed: {e}")
                return False
        return False
    
    def health_check(self) -> Dict[str, Any]:
        """Check encryption service health"""
        try:
            # Test encryption/decryption
            test_data = "health_check_test"
            encrypted = self.encrypt_sensitive_data(test_data)
            decrypted = self.decrypt_sensitive_data(encrypted)
            
            encryption_working = (decrypted == test_data)
            
            # Check key status
            key_id, _ = self.data_encryption.key_manager.get_current_key()
            needs_rotation = self.data_encryption.key_manager.should_rotate_key()
            
            return {
                'status': 'healthy' if encryption_working else 'error',
                'encryption_working': encryption_working,
                'current_key_id': key_id,
                'needs_key_rotation': needs_rotation,
                'total_keys': len(self.data_encryption.key_manager.keys),
                'secrets_loaded': len(self.secret_manager.secrets_cache)
            }
            
        except Exception as e:
            logger.error(f"Encryption health check failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'encryption_working': False
            }

# Global encryption service instance
encryption_service = EncryptionService()