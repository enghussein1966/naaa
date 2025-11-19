"""
Encryption Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from pydantic import BaseModel
from typing import Dict, Any, Optional
import os
from ..encryption import (
    encrypt_sensitive_data, 
    decrypt_sensitive_data,
    encrypt_medical_file,
    decrypt_medical_file
)


# Create router
router = APIRouter(prefix="/api/encryption", tags=["Encryption"])


# Pydantic models for request/response
class EncryptionRequest(BaseModel):
    data: str
    operation: str  # encrypt or decrypt


class EncryptionResponse(BaseModel):
    success: bool
    result: Optional[str] = None
    error: Optional[str] = None


class FileEncryptionRequest(BaseModel):
    file_path: str
    operation: str  # encrypt or decrypt


class FileEncryptionResponse(BaseModel):
    success: bool
    output_path: Optional[str] = None
    error: Optional[str] = None


def require_encryption_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require encryption permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.SYSTEM_ADMIN)
    pass


@router.post("/data", response_model=EncryptionResponse)
async def encrypt_decrypt_data(
    request: EncryptionRequest,
    user_id: int = Depends(require_encryption_permission)
):
    """
    Encrypt or decrypt sensitive data
    """
    try:
        if request.operation == "encrypt":
            # Encrypt the data
            encrypted_data = encrypt_sensitive_data(request.data)
            # Convert to string for JSON serialization
            result = encrypted_data.decode('utf-8')
        elif request.operation == "decrypt":
            # Decrypt the data
            encrypted_bytes = request.data.encode('utf-8')
            result = decrypt_sensitive_data(encrypted_bytes)
        else:
            raise ValueError(
                "Invalid operation. Must be 'encrypt' or 'decrypt'"
            )
        
        return EncryptionResponse(
            success=True,
            result=result
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/file", response_model=FileEncryptionResponse)
async def encrypt_decrypt_file(
    request: FileEncryptionRequest,
    user_id: int = Depends(require_encryption_permission)
):
    """
    Encrypt or decrypt a file
    """
    try:
        # Check if file exists
        if not os.path.exists(request.file_path):
            raise FileNotFoundError(f"File not found: {request.file_path}")
        
        if request.operation == "encrypt":
            # Encrypt the file
            output_path = encrypt_medical_file(request.file_path)
        elif request.operation == "decrypt":
            # Decrypt the file
            output_path = decrypt_medical_file(request.file_path)
        else:
            raise ValueError("Invalid operation. Must be 'encrypt' or 'decrypt'")
        
        return FileEncryptionResponse(
            success=True,
            output_path=output_path
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-encrypt", response_model=FileEncryptionResponse)
async def upload_and_encrypt_file(
    file: UploadFile = File(...),
    user_id: int = Depends(require_encryption_permission)
):
    """
    Upload and encrypt a file
    """
    try:
        # Save uploaded file temporarily
        temp_file_path = f"temp_{file.filename}"
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Encrypt the file
        encrypted_file_path = encrypt_medical_file(temp_file_path)
        
        # Remove temporary file
        os.remove(temp_file_path)
        
        return FileEncryptionResponse(
            success=True,
            output_path=encrypted_file_path
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))