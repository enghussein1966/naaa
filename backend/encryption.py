"""
Encryption utilities for Medical AI System
"""
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os
from typing import Optional
from .logging_config import logger


class EncryptionManager:
    """Manager for encryption and decryption operations"""
    
    def __init__(self, encryption_key: Optional[bytes] = None):
        """
        Initialize encryption manager
        
        Args:
            encryption_key: Optional encryption key. If not provided, 
            will be generated.
        """
        if encryption_key:
            self.key = encryption_key
        else:
            # Generate a new key
            self.key = Fernet.generate_key()
        
        self.cipher_suite = Fernet(self.key)
    
    def encrypt_data(self, data: str) -> bytes:
        """
        Encrypt data using AES-256
        
        Args:
            data: String data to encrypt
            
        Returns:
            Encrypted data as bytes
        """
        try:
            # Convert string to bytes
            data_bytes = data.encode('utf-8')
            
            # Encrypt the data
            encrypted_data = self.cipher_suite.encrypt(data_bytes)
            
            return encrypted_data
            
        except Exception as e:
            logger.error(f"Error encrypting data: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: bytes) -> str:
        """
        Decrypt data using AES-256
        
        Args:
            encrypted_data: Encrypted data as bytes
            
        Returns:
            Decrypted data as string
        """
        try:
            # Decrypt the data
            decrypted_data = self.cipher_suite.decrypt(encrypted_data)
            
            # Convert bytes to string
            decrypted_string = decrypted_data.decode('utf-8')
            
            return decrypted_string
            
        except Exception as e:
            logger.error(f"Error decrypting data: {e}")
            raise
    
    def encrypt_file(
        self, 
        file_path: str, 
        output_path: Optional[str] = None
    ) -> str:
        """
        Encrypt a file using AES-256
        
        Args:
            file_path: Path to the file to encrypt
            output_path: Optional output path for encrypted file
            
        Returns:
            Path to the encrypted file
        """
        try:
            # Read the file
            with open(file_path, 'rb') as file:
                file_data = file.read()
            
            # Encrypt the data
            encrypted_data = self.cipher_suite.encrypt(file_data)
            
            # Determine output path
            if not output_path:
                output_path = f"{file_path}.encrypted"
            
            # Write the encrypted data to file
            with open(output_path, 'wb') as encrypted_file:
                encrypted_file.write(encrypted_data)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error encrypting file {file_path}: {e}")
            raise
    
    def decrypt_file(
        self, 
        encrypted_file_path: str, 
        output_path: Optional[str] = None
    ) -> str:
        """
        Decrypt a file using AES-256
        
        Args:
            encrypted_file_path: Path to the encrypted file
            output_path: Optional output path for decrypted file
            
        Returns:
            Path to the decrypted file
        """
        try:
            # Read the encrypted file
            with open(encrypted_file_path, 'rb') as encrypted_file:
                encrypted_data = encrypted_file.read()
            
            # Decrypt the data
            decrypted_data = self.cipher_suite.decrypt(encrypted_data)
            
            # Determine output path
            if not output_path:
                # Remove .encrypted extension if present
                if encrypted_file_path.endswith('.encrypted'):
                    output_path = encrypted_file_path[:-10]
                else:
                    output_path = f"{encrypted_file_path}.decrypted"
            
            # Write the decrypted data to file
            with open(output_path, 'wb') as decrypted_file:
                decrypted_file.write(decrypted_data)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error decrypting file {encrypted_file_path}: {e}")
            raise
    
    def get_encryption_key(self) -> bytes:
        """
        Get the encryption key
        
        Returns:
            Encryption key as bytes
        """
        return self.key
    
    def save_key_to_file(self, key_file_path: str):
        """
        Save the encryption key to a file
        
        Args:
            key_file_path: Path to save the key file
        """
        try:
            with open(key_file_path, 'wb') as key_file:
                key_file.write(self.key)
        except Exception as e:
            logger.error(
                f"Error saving encryption key to {key_file_path}: {e}"
            )
            raise
    
    @staticmethod
    def load_key_from_file(key_file_path: str) -> bytes:
        """
        Load an encryption key from a file
        
        Args:
            key_file_path: Path to the key file
            
        Returns:
            Encryption key as bytes
        """
        try:
            with open(key_file_path, 'rb') as key_file:
                key = key_file.read()
            return key
        except Exception as e:
            logger.error(
                f"Error loading encryption key from {key_file_path}: {e}"
            )
            raise
    
    @staticmethod
    def generate_key_from_password(
        password: str, 
        salt: Optional[bytes] = None
    ) -> bytes:
        """
        Generate an encryption key from a password
        
        Args:
            password: Password to derive key from
            salt: Optional salt. If not provided, will be generated.
            
        Returns:
            Encryption key as bytes
        """
        try:
            # Generate salt if not provided
            if not salt:
                salt = os.urandom(16)
            
            # Derive key from password
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            
            return key
        except Exception as e:
            logger.error(f"Error generating key from password: {e}")
            raise


# Global encryption manager instance
# In a production system, the key should be securely stored and retrieved
encryption_manager = EncryptionManager()


def encrypt_sensitive_data(data: str) -> bytes:
    """
    Encrypt sensitive data
    
    Args:
        data: String data to encrypt
        
    Returns:
        Encrypted data as bytes
    """
    return encryption_manager.encrypt_data(data)


def decrypt_sensitive_data(encrypted_data: bytes) -> str:
    """
    Decrypt sensitive data
    
    Args:
        encrypted_data: Encrypted data as bytes
        
    Returns:
        Decrypted data as string
    """
    return encryption_manager.decrypt_data(encrypted_data)


def encrypt_medical_file(
    file_path: str, 
    output_path: Optional[str] = None
) -> str:
    """
    Encrypt a medical file
    
    Args:
        file_path: Path to the file to encrypt
        output_path: Optional output path for encrypted file
        
    Returns:
        Path to the encrypted file
    """
    return encryption_manager.encrypt_file(file_path, output_path)


def decrypt_medical_file(
    encrypted_file_path: str, 
    output_path: Optional[str] = None
) -> str:
    """
    Decrypt a medical file
    
    Args:
        encrypted_file_path: Path to the encrypted file
        output_path: Optional output path for decrypted file
        
    Returns:
        Path to the decrypted file
    """
    return encryption_manager.decrypt_file(encrypted_file_path, output_path)