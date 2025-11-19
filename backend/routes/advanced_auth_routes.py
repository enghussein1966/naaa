"""
Advanced Authentication Routes
OAuth, SMS, and Messaging APIs
"""
from fastapi import APIRouter, HTTPException, Request, Depends
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
import secrets

from ..services.oauth_service import oauth_service
from ..services.sms_service import sms_service
from ..services.messaging_service import messaging_service
from ..models_advanced_auth import AuthProvider, MessageType
from ..utils.logger import logger

router = APIRouter(prefix="/api/auth", tags=["Advanced Authentication"])


# ============================================================================
# Pydantic Models
# ============================================================================

class OAuthInitRequest(BaseModel):
    """OAuth initialization request"""
    provider: str  # "gmail", "yahoo", "github"
    redirect_uri: str


class OAuthCallbackRequest(BaseModel):
    """OAuth callback request"""
    provider: str
    code: str
    state: str
    redirect_uri: str


class PhoneRegisterRequest(BaseModel):
    """Phone registration request"""
    phone_number: str
    country_code: str
    country_name: str
    
    @validator('phone_number')
    def validate_phone(cls, v):
        # Remove any spaces or dashes
        v = v.replace(' ', '').replace('-', '')
        if not v.isdigit():
            raise ValueError('Phone number must contain only digits')
        if len(v) < 7 or len(v) > 15:
            raise ValueError('Phone number must be between 7 and 15 digits')
        return v


class PhoneVerifyRequest(BaseModel):
    """Phone verification request"""
    phone_number: str
    country_code: str
    otp_code: str
    password: Optional[str] = None


class SendSMSRequest(BaseModel):
    """Send SMS request"""
    receiver_id: int
    phone_number: str
    message: str


class SendEmailRequest(BaseModel):
    """Send email request"""
    receiver_id: int
    email_address: EmailStr
    subject: str
    body: str
    html_body: Optional[str] = None


class SendNotificationRequest(BaseModel):
    """Send notification request"""
    receiver_id: int
    subject: str
    body: str


# ============================================================================
# OAuth Routes
# ============================================================================

@router.get("/oauth/providers")
async def get_oauth_providers():
    """Get list of supported OAuth providers"""
    return {
        "success": True,
        "providers": [
            {
                "id": "gmail",
                "name": "Google",
                "icon": "google",
                "description": "Sign in with your Google account"
            },
            {
                "id": "yahoo",
                "name": "Yahoo",
                "icon": "yahoo",
                "description": "Sign in with your Yahoo account"
            },
            {
                "id": "github",
                "name": "GitHub",
                "icon": "github",
                "description": "Sign in with your GitHub account"
            }
        ]
    }


@router.post("/oauth/init")
async def init_oauth(request: OAuthInitRequest):
    """
    Initialize OAuth flow
    
    Returns authorization URL for user to visit
    """
    try:
        # Map provider string to enum
        provider_map = {
            "gmail": AuthProvider.GMAIL,
            "yahoo": AuthProvider.YAHOO,
            "github": AuthProvider.GITHUB
        }
        
        provider = provider_map.get(request.provider.lower())
        if not provider:
            raise HTTPException(status_code=400, detail="Invalid provider")
        
        # Generate random state for CSRF protection
        state = secrets.token_urlsafe(32)
        
        # Get authorization URL
        result = oauth_service.get_authorization_url(
            provider=provider,
            redirect_uri=request.redirect_uri,
            state=state
        )
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"OAuth init error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/oauth/callback")
async def oauth_callback(request: OAuthCallbackRequest, req: Request):
    """
    Handle OAuth callback
    
    Exchange code for token and create/login user
    """
    try:
        # Map provider string to enum
        provider_map = {
            "gmail": AuthProvider.GMAIL,
            "yahoo": AuthProvider.YAHOO,
            "github": AuthProvider.GITHUB
        }
        
        provider = provider_map.get(request.provider.lower())
        if not provider:
            raise HTTPException(status_code=400, detail="Invalid provider")
        
        # Exchange code for token
        token_result = oauth_service.exchange_code_for_token(
            provider=provider,
            code=request.code,
            redirect_uri=request.redirect_uri
        )
        
        if not token_result['success']:
            raise HTTPException(status_code=400, detail=token_result['error'])
        
        # Authenticate or create user
        client_ip = req.client.host if req.client else None
        user_agent = req.headers.get('user-agent')
        
        auth_result = oauth_service.authenticate_or_create_user(
            provider=provider,
            access_token=token_result['access_token'],
            refresh_token=token_result.get('refresh_token'),
            expires_in=token_result.get('expires_in'),
            ip_address=client_ip,
            user_agent=user_agent
        )
        
        if not auth_result['success']:
            raise HTTPException(status_code=400, detail=auth_result['error'])
        
        return auth_result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"OAuth callback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Phone/SMS Routes
# ============================================================================

@router.get("/phone/countries")
async def get_countries():
    """Get list of supported countries for phone registration"""
    result = sms_service.get_countries()
    
    if not result['success']:
        raise HTTPException(status_code=500, detail=result['error'])
    
    return result


@router.post("/phone/send-otp")
async def send_otp(request: PhoneRegisterRequest):
    """
    Send OTP to phone number
    
    First step of phone registration/login
    """
    try:
        result = sms_service.send_otp(
            phone_number=request.phone_number,
            country_code=request.country_code,
            country_name=request.country_name
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send OTP error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/phone/verify-otp")
async def verify_otp(request: PhoneVerifyRequest, req: Request):
    """
    Verify OTP and create/login user
    
    Second step of phone registration/login
    """
    try:
        result = sms_service.verify_otp(
            phone_number=request.phone_number,
            country_code=request.country_code,
            otp_code=request.otp_code,
            password=request.password
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Verify OTP error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Messaging Routes
# ============================================================================

@router.post("/messages/send-sms")
async def send_sms_message(request: SendSMSRequest):
    """Send SMS message to user"""
    try:
        result = messaging_service.send_sms(
            receiver_id=request.receiver_id,
            phone_number=request.phone_number,
            message=request.message
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send SMS error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/messages/send-email")
async def send_email_message(request: SendEmailRequest):
    """Send email message to user"""
    try:
        result = messaging_service.send_email(
            receiver_id=request.receiver_id,
            email_address=request.email_address,
            subject=request.subject,
            body=request.body,
            html_body=request.html_body
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send email error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/messages/send-notification")
async def send_notification_message(request: SendNotificationRequest):
    """Send in-app notification to user"""
    try:
        result = messaging_service.send_notification(
            receiver_id=request.receiver_id,
            subject=request.subject,
            body=request.body
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send notification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/messages/{user_id}")
async def get_user_messages(
    user_id: int,
    message_type: Optional[str] = None,
    unread_only: bool = False,
    limit: int = 50,
    offset: int = 0
):
    """Get messages for a user"""
    try:
        # Convert message_type string to enum
        msg_type = None
        if message_type:
            type_map = {
                "sms": MessageType.SMS,
                "email": MessageType.EMAIL,
                "notification": MessageType.NOTIFICATION
            }
            msg_type = type_map.get(message_type.lower())
        
        result = messaging_service.get_user_messages(
            user_id=user_id,
            message_type=msg_type,
            unread_only=unread_only,
            limit=limit,
            offset=offset
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get messages error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/messages/{message_id}/read")
async def mark_message_read(message_id: int, user_id: int):
    """Mark message as read"""
    try:
        result = messaging_service.mark_as_read(
            message_id=message_id,
            user_id=user_id
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Mark read error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/messages/{user_id}/unread-count")
async def get_unread_count(user_id: int):
    """Get count of unread messages"""
    try:
        result = messaging_service.get_unread_count(user_id=user_id)
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get unread count error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
