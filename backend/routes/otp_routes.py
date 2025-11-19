"""
OTP (One-Time Password) Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import pyotp
import qrcode
import io
import base64
from ..rbac import rbac_manager


# Create router
router = APIRouter(prefix="/api/otp", tags=["Two-Factor Authentication"])


# Pydantic models for request/response
class OTPSetupRequest(BaseModel):
    user_id: int
    email: str


class OTPSetupResponse(BaseModel):
    success: bool
    qr_code: Optional[str] = None  # Base64 encoded QR code
    secret: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None


class OTPVerifyRequest(BaseModel):
    user_id: int
    token: str
    secret: str


class OTPVerifyResponse(BaseModel):
    success: bool
    valid: bool
    message: Optional[str] = None
    error: Optional[str] = None


class OTPDisableRequest(BaseModel):
    user_id: int
    secret: str


class OTPDisableResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


def require_otp_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require OTP permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.MANAGE_USERS)
    pass


@router.post("/setup", response_model=OTPSetupResponse)
async def setup_otp(
    request: OTPSetupRequest,
    user_id: int = Depends(require_otp_permission)
):
    """
    Setup OTP for a user
    """
    try:
        # Generate a new secret
        secret = pyotp.random_base32()
        
        # Create TOTP instance
        totp = pyotp.TOTP(secret)
        
        # Generate provisioning URI
        provisioning_uri = totp.provisioning_uri(
            name=request.email,
            issuer_name="Medical AI System"
        )
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return OTPSetupResponse(
            success=True,
            qr_code=img_str,
            secret=secret,
            message=(
                "OTP setup successful. Scan the QR code with your "
                "authenticator app."
            )
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify", response_model=OTPVerifyResponse)
async def verify_otp(
    request: OTPVerifyRequest,
    user_id: int = Depends(require_otp_permission)
):
    """
    Verify OTP token
    """
    try:
        # Create TOTP instance
        totp = pyotp.TOTP(request.secret)
        
        # Verify token
        is_valid = totp.verify(request.token)
        
        if is_valid:
            return OTPVerifyResponse(
                success=True,
                valid=True,
                message="OTP verification successful"
            )
        else:
            return OTPVerifyResponse(
                success=True,
                valid=False,
                message="Invalid OTP token"
            )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/disable", response_model=OTPDisableResponse)
async def disable_otp(
    request: OTPDisableRequest,
    user_id: int = Depends(require_otp_permission)
):
    """
    Disable OTP for a user
    """
    try:
        # In a real implementation, you would:
        # 1. Verify the current OTP token
        # 2. Remove the secret from the user's record
        # 3. Update the user's 2FA status
        
        # For now, we'll just return a success message
        return OTPDisableResponse(
            success=True,
            message="OTP disabled successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{user_id}")
async def get_otp_status(
    user_id: int
):
    """
    Get OTP status for a user
    """
    try:
        # In a real implementation, you would check if the user has 2FA enabled
        # For now, we'll return a placeholder response
        return {
            "success": True,
            "user_id": user_id,
            "otp_enabled": False,
            "message": "OTP is not currently enabled for this user"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))