"""
Open Developer API Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import uuid
from ..rbac import rbac_manager, Permission


# Create router
router = APIRouter(prefix="/api/developer", tags=["Developer API"])


# Pydantic models for request/response
class APIKeyCreateRequest(BaseModel):
    user_id: int
    name: str
    permissions: List[str]


class APIKeyCreateResponse(BaseModel):
    success: bool
    api_key: Optional[str] = None
    key_id: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None


class APIKeyRevokeRequest(BaseModel):
    key_id: str
    user_id: int


class APIKeyRevokeResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


class APIKeyInfoResponse(BaseModel):
    success: bool
    key_id: str
    name: str
    created_at: str
    last_used: Optional[str] = None
    permissions: List[str]
    is_active: bool
    error: Optional[str] = None


class APIUsageRequest(BaseModel):
    key_id: str
    endpoint: str
    method: str
    status_code: int
    duration: float


class APIUsageResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


# In-memory storage for API keys (in production, this would be in a database)
api_keys = {}
api_usage_logs = []


def verify_api_key(x_api_key: str = Header(None)):
    """
    Dependency to verify API key
    """
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key required")
    
    # Check if API key exists and is active
    if x_api_key not in api_keys or not api_keys[x_api_key].get('is_active', False):
        raise HTTPException(status_code=401, detail="Invalid or inactive API key")
    
    # Update last used timestamp
    api_keys[x_api_key]['last_used'] = "2025-06-07T10:00:00Z"  # Mock timestamp
    
    return x_api_key


def require_developer_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require developer permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.SYSTEM_ADMIN)
    pass


@router.post("/keys", response_model=APIKeyCreateResponse)
async def create_api_key(
    request: APIKeyCreateRequest,
    user_id: int = Depends(require_developer_permission)
):
    """
    Create a new API key for a user
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Generate a new API key
        api_key = str(uuid.uuid4())
        key_id = str(uuid.uuid4())
        
        # Store the API key
        api_keys[api_key] = {
            'key_id': key_id,
            'user_id': request.user_id,
            'name': request.name,
            'permissions': request.permissions,
            'created_at': "2025-06-07T10:00:00Z",  # Mock timestamp
            'last_used': None,
            'is_active': True
        }
        
        return APIKeyCreateResponse(
            success=True,
            api_key=api_key,
            key_id=key_id,
            message="API key created successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/keys", response_model=APIKeyRevokeResponse)
async def revoke_api_key(
    request: APIKeyRevokeRequest,
    user_id: int = Depends(require_developer_permission)
):
    """
    Revoke an API key
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Find and revoke the API key
        api_key_to_revoke = None
        for api_key, key_info in api_keys.items():
            if key_info['key_id'] == request.key_id:
                api_key_to_revoke = api_key
                break
        
        if api_key_to_revoke:
            api_keys[api_key_to_revoke]['is_active'] = False
            return APIKeyRevokeResponse(
                success=True,
                message="API key revoked successfully"
            )
        else:
            raise HTTPException(status_code=404, detail="API key not found")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/keys/{key_id}", response_model=APIKeyInfoResponse)
async def get_api_key_info(
    key_id: str,
    user_id: int = Depends(require_developer_permission)
):
    """
    Get information about an API key
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Find the API key
        for api_key, key_info in api_keys.items():
            if key_info['key_id'] == key_id:
                return APIKeyInfoResponse(
                    success=True,
                    key_id=key_info['key_id'],
                    name=key_info['name'],
                    created_at=key_info['created_at'],
                    last_used=key_info['last_used'],
                    permissions=key_info['permissions'],
                    is_active=key_info['is_active']
                )
        
        raise HTTPException(status_code=404, detail="API key not found")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/keys", response_model=List[APIKeyInfoResponse])
async def list_api_keys(
    user_id: int = Depends(require_developer_permission)
):
    """
    List all API keys for a user
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Return all API keys
        keys_info = []
        for api_key, key_info in api_keys.items():
            keys_info.append(APIKeyInfoResponse(
                success=True,
                key_id=key_info['key_id'],
                name=key_info['name'],
                created_at=key_info['created_at'],
                last_used=key_info['last_used'],
                permissions=key_info['permissions'],
                is_active=key_info['is_active']
            ))
        
        return keys_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/usage", response_model=APIUsageResponse)
async def log_api_usage(
    request: APIUsageRequest,
    user_id: int = Depends(require_developer_permission)
):
    """
    Log API usage statistics
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Log the usage
        api_usage_logs.append({
            'key_id': request.key_id,
            'endpoint': request.endpoint,
            'method': request.method,
            'status_code': request.status_code,
            'duration': request.duration,
            'timestamp': "2025-06-07T10:00:00Z"  # Mock timestamp
        })
        
        return APIUsageResponse(
            success=True,
            message="API usage logged successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/usage/{key_id}")
async def get_api_usage(
    key_id: str,
    limit: int = 100,
    user_id: int = Depends(require_developer_permission)
):
    """
    Get API usage statistics for a key
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Filter usage logs for this key
        key_usage = [
            log for log in api_usage_logs 
            if log['key_id'] == key_id
        ][:limit]
        
        return {
            'success': True,
            'usage_logs': key_usage,
            'count': len(key_usage)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documentation")
async def get_api_documentation():
    """
    Get API documentation
    """
    try:
        documentation = {
            'title': 'Medical AI System Developer API',
            'version': '1.0.0',
            'description': 'API for accessing medical AI analysis services',
            'endpoints': {
                '/api/analyze/basic': {
                    'method': 'POST',
                    'description': 'Analyze basic medical data using AI models',
                    'parameters': {
                        'lab_values': 'Dictionary of laboratory values',
                        'algorithm': 'Algorithm to use for analysis (optional)'
                    },
                    'response': 'Analysis results with probability and recommendations'
                },
                '/api/analyze/image': {
                    'method': 'POST',
                    'description': 'Analyze medical image using CNN',
                    'parameters': {
                        'image': 'Base64 encoded image data'
                    },
                    'response': 'Image analysis results with abnormality detection'
                },
                '/api/analyze/timeseries': {
                    'method': 'POST',
                    'description': 'Analyze time series medical data using LSTM',
                    'parameters': {
                        'time_values': 'List of time series values'
                    },
                    'response': 'Time series analysis results with future trends'
                },
                '/api/analyze/anomaly': {
                    'method': 'POST',
                    'description': 'Detect anomalies in medical data',
                    'parameters': {
                        'values': 'List of laboratory values'
                    },
                    'response': 'Anomaly detection results with indices and scores'
                }
            },
            'authentication': {
                'type': 'API Key',
                'header': 'X-API-Key',
                'description': 'Include your API key in the X-API-Key header'
            },
            'rate_limits': {
                'free_tier': '100 requests per hour',
                'paid_tier': '1000 requests per hour',
                'enterprise_tier': 'Unlimited requests'
            }
        }
        
        return {
            'success': True,
            'documentation': documentation
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))