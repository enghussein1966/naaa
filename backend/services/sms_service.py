"""
SMS Service with Phone Number Verification
Supports multiple SMS providers (Twilio, Nexmo, etc.)
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import random
import string
import requests
import os

from ..models_advanced_auth import (
    User, PhoneVerification, SMSProvider, Country,
    Message, MessageType, MessageStatus, AuthProvider, LoginHistory
)
from ..database import SessionLocal
from ..security import create_access_token, get_password_hash
from ..utils.logger import logger


class SMSService:
    """Service for handling SMS operations"""
    
    def __init__(self):
        """Initialize SMS service"""
        self.db = None
    
    def get_countries(self) -> Dict[str, Any]:
        """
        Get list of supported countries
        
        Returns:
            Dictionary with countries list
        """
        try:
            self.db = SessionLocal()
            
            countries = self.db.query(Country).filter(
                Country.is_active == True
            ).order_by(Country.name).all()
            
            countries_list = [
                {
                    'id': c.id,
                    'name': c.name,
                    'name_ar': c.name_ar,
                    'code': c.code,
                    'iso_code': c.iso_code,
                    'flag_emoji': c.flag_emoji
                }
                for c in countries
            ]
            
            return {
                'success': True,
                'countries': countries_list,
                'total': len(countries_list)
            }
            
        except Exception as e:
            logger.error(f"Error getting countries: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def generate_otp(self, length: int = 6) -> str:
        """
        Generate random OTP code
        
        Args:
            length: Length of OTP code
            
        Returns:
            OTP code as string
        """
        return ''.join(random.choices(string.digits, k=length))
    
    def send_otp(
        self,
        phone_number: str,
        country_code: str,
        country_name: str
    ) -> Dict[str, Any]:
        """
        Send OTP to phone number
        
        Args:
            phone_number: Phone number without country code
            country_code: Country code (e.g., "+966")
            country_name: Country name
            
        Returns:
            Dictionary with result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            # Format full phone number
            full_phone = f"{country_code}{phone_number}"
            
            # Generate OTP
            otp_code = self.generate_otp()
            otp_expires_at = datetime.utcnow() + timedelta(minutes=10)
            
            # Check for existing verification
            existing = self.db.query(PhoneVerification).filter(
                PhoneVerification.phone_number == phone_number,
                PhoneVerification.country_code == country_code,
                PhoneVerification.is_verified == False,
                PhoneVerification.otp_expires_at > datetime.utcnow()
            ).first()
            
            if existing:
                # Update existing verification
                existing.otp_code = otp_code
                existing.otp_expires_at = otp_expires_at
                existing.attempts = 0
                verification = existing
            else:
                # Create new verification
                verification = PhoneVerification(
                    phone_number=phone_number,
                    country_code=country_code,
                    country_name=country_name,
                    otp_code=otp_code,
                    otp_expires_at=otp_expires_at
                )
                self.db.add(verification)
            
            self.db.commit()
            self.db.refresh(verification)
            
            # Send SMS
            message_body = f"Your verification code is: {otp_code}\nValid for 10 minutes."
            
            sms_result = self._send_sms(full_phone, message_body)
            
            if not sms_result['success']:
                return {
                    'success': False,
                    'error': 'Failed to send SMS',
                    'details': sms_result.get('error')
                }
            
            # Log message
            message = Message(
                receiver_id=None,
                message_type=MessageType.SMS,
                body=message_body,
                phone_number=full_phone,
                status=MessageStatus.SENT,
                sent_at=datetime.utcnow(),
                provider_message_id=sms_result.get('message_id'),
                provider_name=sms_result.get('provider_name')
            )
            self.db.add(message)
            self.db.commit()
            
            logger.info(f"OTP sent to {full_phone}")
            
            return {
                'success': True,
                'verification_id': verification.id,
                'phone_number': full_phone,
                'expires_at': otp_expires_at.isoformat(),
                'message': 'OTP sent successfully'
            }
            
        except Exception as e:
            logger.error(f"Error sending OTP: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def verify_otp(
        self,
        phone_number: str,
        country_code: str,
        otp_code: str,
        password: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify OTP and create/login user
        
        Args:
            phone_number: Phone number
            country_code: Country code
            otp_code: OTP code to verify
            password: Password for new account (optional)
            
        Returns:
            Dictionary with result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            # Find verification
            verification = self.db.query(PhoneVerification).filter(
                PhoneVerification.phone_number == phone_number,
                PhoneVerification.country_code == country_code,
                PhoneVerification.is_verified == False,
                PhoneVerification.otp_expires_at > datetime.utcnow()
            ).first()
            
            if not verification:
                return {
                    'success': False,
                    'error': 'No valid verification found or OTP expired'
                }
            
            # Check attempts
            if verification.attempts >= verification.max_attempts:
                return {
                    'success': False,
                    'error': 'Maximum verification attempts exceeded'
                }
            
            # Verify OTP
            if verification.otp_code != otp_code:
                verification.attempts += 1
                self.db.commit()
                
                remaining = verification.max_attempts - verification.attempts
                return {
                    'success': False,
                    'error': 'Invalid OTP code',
                    'remaining_attempts': remaining
                }
            
            # OTP is correct
            verification.is_verified = True
            verification.verified_at = datetime.utcnow()
            
            # Check if user exists
            full_phone = f"{country_code}{phone_number}"
            user = self.db.query(User).filter(User.phone_number == full_phone).first()
            
            if user:
                # Existing user - login
                user.is_verified = True
                user.last_login = datetime.utcnow()
                message = "Login successful"
            else:
                # New user - create account
                user = User(
                    phone_number=full_phone,
                    country_code=country_code,
                    country_name=verification.country_name,
                    hashed_password=get_password_hash(password) if password else None,
                    is_verified=True,
                    is_active=True,
                    last_login=datetime.utcnow()
                )
                self.db.add(user)
                self.db.flush()
                message = "Account created successfully"
            
            # Link verification to user
            verification.user_id = user.id
            
            self.db.commit()
            
            # Log login
            login_record = LoginHistory(
                user_id=user.id,
                auth_provider=AuthProvider.PHONE,
                success=True
            )
            self.db.add(login_record)
            self.db.commit()
            
            # Create JWT token
            token_data = {
                "sub": str(user.id),
                "phone": user.phone_number,
                "provider": "phone"
            }
            jwt_token = create_access_token(token_data)
            
            return {
                'success': True,
                'user_id': user.id,
                'phone_number': user.phone_number,
                'access_token': jwt_token,
                'message': message
            }
            
        except Exception as e:
            logger.error(f"Error verifying OTP: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def _send_sms(self, phone_number: str, message: str) -> Dict[str, Any]:
        """
        Send SMS using configured provider
        
        Args:
            phone_number: Full phone number with country code
            message: Message text
            
        Returns:
            Dictionary with result
        """
        try:
            self.db = SessionLocal()
            
            # Get active SMS provider
            provider = self.db.query(SMSProvider).filter(
                SMSProvider.is_active == True
            ).order_by(SMSProvider.priority.desc()).first()
            
            if not provider:
                # Try environment variables for Twilio
                account_sid = os.getenv("TWILIO_ACCOUNT_SID")
                auth_token = os.getenv("TWILIO_AUTH_TOKEN")
                from_number = os.getenv("TWILIO_FROM_NUMBER")
                
                if account_sid and auth_token and from_number:
                    return self._send_via_twilio(
                        phone_number,
                        message,
                        account_sid,
                        auth_token,
                        from_number
                    )
                
                logger.warning("No SMS provider configured")
                # For development: just log the message
                logger.info(f"[DEV] SMS to {phone_number}: {message}")
                return {
                    'success': True,
                    'message_id': f"dev_{datetime.utcnow().timestamp()}",
                    'provider_name': 'development'
                }
            
            # Send via configured provider
            if provider.name.lower() == "twilio":
                return self._send_via_twilio(
                    phone_number,
                    message,
                    provider.api_key,
                    provider.api_secret,
                    provider.sender_id
                )
            elif provider.name.lower() == "nexmo":
                return self._send_via_nexmo(
                    phone_number,
                    message,
                    provider.api_key,
                    provider.api_secret
                )
            else:
                return {
                    'success': False,
                    'error': f'Provider {provider.name} not implemented'
                }
                
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def _send_via_twilio(
        self,
        to_number: str,
        message: str,
        account_sid: str,
        auth_token: str,
        from_number: str
    ) -> Dict[str, Any]:
        """Send SMS via Twilio"""
        try:
            url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
            
            data = {
                "To": to_number,
                "From": from_number,
                "Body": message
            }
            
            response = requests.post(
                url,
                data=data,
                auth=(account_sid, auth_token),
                timeout=10
            )
            
            if response.status_code == 201:
                result = response.json()
                return {
                    'success': True,
                    'message_id': result.get('sid'),
                    'provider_name': 'Twilio'
                }
            else:
                logger.error(f"Twilio error: {response.text}")
                return {
                    'success': False,
                    'error': 'Twilio API error'
                }
                
        except Exception as e:
            logger.error(f"Twilio exception: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _send_via_nexmo(
        self,
        to_number: str,
        message: str,
        api_key: str,
        api_secret: str
    ) -> Dict[str, Any]:
        """Send SMS via Nexmo/Vonage"""
        try:
            url = "https://rest.nexmo.com/sms/json"
            
            data = {
                "api_key": api_key,
                "api_secret": api_secret,
                "to": to_number,
                "from": "MedicalAI",
                "text": message
            }
            
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                messages = result.get('messages', [])
                if messages and messages[0].get('status') == '0':
                    return {
                        'success': True,
                        'message_id': messages[0].get('message-id'),
                        'provider_name': 'Nexmo'
                    }
            
            logger.error(f"Nexmo error: {response.text}")
            return {
                'success': False,
                'error': 'Nexmo API error'
            }
            
        except Exception as e:
            logger.error(f"Nexmo exception: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# Global SMS service instance
sms_service = SMSService()
