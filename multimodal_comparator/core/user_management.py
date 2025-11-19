"""
User Management System

Handles user registration, authentication workflows, and user lifecycle:
- Registration flows for Doctors, Students, General Users
- Login and password reset workflows
- User profile management
- Account verification and activation
"""

import secrets
# import smtplib
# from email.mime.text import MimeText
# from email.mime.multipart import MimeMultipart
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import re
import logging

from .security import SecurityContext, InputValidator, PasswordManager
from .auth import AuthenticationManager, UserRole
from .subscription import SubscriptionManager, SubscriptionTier
from .audit import SecurityMonitor, SecurityEventType, ThreatLevel
from .encryption import EncryptionService

logger = logging.getLogger(__name__)

class UserType(Enum):
    """Types of users in the system"""
    GENERAL = "general"
    STUDENT = "student"
    DOCTOR = "doctor"

class AccountStatus(Enum):
    """Account status types"""
    PENDING_VERIFICATION = "pending_verification"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DEACTIVATED = "deactivated"
    LOCKED = "locked"

@dataclass
class UserProfile:
    """User profile information"""
    user_id: str
    username: str
    email: str
    user_type: UserType
    user_role: UserRole
    account_status: AccountStatus
    created_at: datetime
    last_login: Optional[datetime] = None
    verified_at: Optional[datetime] = None
    
    # Profile fields
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    organization: Optional[str] = None
    phone: Optional[str] = None
    
    # Security fields
    failed_login_attempts: int = 0
    locked_until: Optional[datetime] = None
    password_reset_token: Optional[str] = None
    password_reset_expires: Optional[datetime] = None
    verification_token: Optional[str] = None
    verification_expires: Optional[datetime] = None
    
    # Professional verification (for doctors/students)
    license_number: Optional[str] = None
    institution: Optional[str] = None
    verification_documents: List[str] = None
    professional_verified: bool = False
    
    def __post_init__(self):
        if self.verification_documents is None:
            self.verification_documents = []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'user_type': self.user_type.value,
            'user_role': self.user_role.value,
            'account_status': self.account_status.value,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'verified_at': self.verified_at.isoformat() if self.verified_at else None,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'organization': self.organization,
            'phone': self.phone,
            'failed_login_attempts': self.failed_login_attempts,
            'professional_verified': self.professional_verified
        }

class RegistrationData:
    """Registration form data"""
    
    def __init__(self, **kwargs):
        self.username = kwargs.get('username', '').strip()
        self.email = kwargs.get('email', '').strip().lower()
        self.password = kwargs.get('password', '')
        self.confirm_password = kwargs.get('confirm_password', '')
        self.user_type = kwargs.get('user_type', UserType.GENERAL.value)
        self.first_name = kwargs.get('first_name', '').strip()
        self.last_name = kwargs.get('last_name', '').strip()
        self.organization = kwargs.get('organization', '').strip()
        self.phone = kwargs.get('phone', '').strip()
        
        # Professional fields
        self.license_number = kwargs.get('license_number', '').strip()
        self.institution = kwargs.get('institution', '').strip()
        
        # Terms and conditions
        self.accept_terms = kwargs.get('accept_terms', False)
        self.accept_privacy = kwargs.get('accept_privacy', False)

class UserValidator:
    """Validates user input and business rules"""
    
    def __init__(self):
        self.input_validator = InputValidator()
        
        # Validation patterns
        self.username_pattern = re.compile(r'^[a-zA-Z0-9_.-]{3,30}$')
        self.email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        self.phone_pattern = re.compile(r'^\+?[\d\s\-\(\)]{10,20}$')
        self.license_pattern = re.compile(r'^[A-Z0-9]{6,20}$')
    
    def validate_registration(self, data: RegistrationData) -> Tuple[bool, List[str]]:
        """Validate registration data"""
        errors = []
        
        # Username validation
        if not data.username:
            errors.append("Username is required")
        elif not self.username_pattern.match(data.username):
            errors.append("Username must be 3-30 characters and contain only letters, numbers, dots, hyphens, and underscores")
        
        # Email validation
        if not data.email:
            errors.append("Email is required")
        elif not self.email_pattern.match(data.email):
            errors.append("Please enter a valid email address")
        
        # Password validation
        password_valid, password_errors = self.input_validator.validate_password(data.password)
        if not password_valid:
            errors.extend(password_errors)
        
        if data.password != data.confirm_password:
            errors.append("Passwords do not match")
        
        # User type validation
        try:
            user_type = UserType(data.user_type)
        except ValueError:
            errors.append("Invalid user type")
            user_type = None
        
        # Name validation
        if not data.first_name:
            errors.append("First name is required")
        elif len(data.first_name) < 2:
            errors.append("First name must be at least 2 characters")
        
        if not data.last_name:
            errors.append("Last name is required")
        elif len(data.last_name) < 2:
            errors.append("Last name must be at least 2 characters")
        
        # Phone validation (if provided)
        if data.phone and not self.phone_pattern.match(data.phone):
            errors.append("Please enter a valid phone number")
        
        # Professional validation
        if user_type in [UserType.DOCTOR, UserType.STUDENT]:
            if not data.institution:
                errors.append("Institution is required for medical professionals and students")
            
            if user_type == UserType.DOCTOR:
                if not data.license_number:
                    errors.append("License number is required for doctors")
                elif not self.license_pattern.match(data.license_number.upper()):
                    errors.append("Please enter a valid license number")
        
        # Terms validation
        if not data.accept_terms:
            errors.append("You must accept the terms and conditions")
        
        if not data.accept_privacy:
            errors.append("You must accept the privacy policy")
        
        return len(errors) == 0, errors
    
    def validate_email_format(self, email: str) -> bool:
        """Validate email format"""
        return bool(self.email_pattern.match(email.strip().lower()))
    
    def validate_username_format(self, username: str) -> bool:
        """Validate username format"""
        return bool(self.username_pattern.match(username.strip()))

class EmailService:
    """Handles email notifications"""
    
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"  # Configure based on environment
        self.smtp_port = 587
        self.sender_email = "noreply@multimodalcomparator.com"
        self.sender_password = ""  # Get from environment/secrets
    
    def send_verification_email(self, user_email: str, username: str, verification_token: str) -> bool:
        """Send email verification"""
        try:
            verification_url = f"https://app.multimodalcomparator.com/verify?token={verification_token}"
            
            subject = "Verify Your Email - Multimodal Comparator"
            body = f"""
            Hello {username},
            
            Thank you for registering with Multimodal Comparator!
            
            Please verify your email address by clicking the link below:
            {verification_url}
            
            This link will expire in 24 hours.
            
            If you didn't create this account, please ignore this email.
            
            Best regards,
            The Multimodal Comparator Team
            """
            
            return self._send_email(user_email, subject, body)
            
        except Exception as e:
            logger.error(f"Failed to send verification email: {e}")
            return False
    
    def send_password_reset_email(self, user_email: str, username: str, reset_token: str) -> bool:
        """Send password reset email"""
        try:
            reset_url = f"https://app.multimodalcomparator.com/reset-password?token={reset_token}"
            
            subject = "Password Reset - Multimodal Comparator"
            body = f"""
            Hello {username},
            
            You requested a password reset for your Multimodal Comparator account.
            
            Click the link below to reset your password:
            {reset_url}
            
            This link will expire in 1 hour.
            
            If you didn't request this reset, please ignore this email.
            
            Best regards,
            The Multimodal Comparator Team
            """
            
            return self._send_email(user_email, subject, body)
            
        except Exception as e:
            logger.error(f"Failed to send password reset email: {e}")
            return False
    
    def send_welcome_email(self, user_email: str, username: str, user_type: UserType) -> bool:
        """Send welcome email after verification"""
        try:
            subject = "Welcome to Multimodal Comparator!"
            
            if user_type == UserType.DOCTOR:
                body = f"""
                Welcome Dr. {username},
                
                Your Multimodal Comparator account has been successfully verified!
                
                As a medical professional, you have access to:
                - Advanced comparison algorithms
                - Medical image analysis tools
                - HIPAA-compliant data handling
                - Priority support
                
                Start exploring: https://app.multimodalcomparator.com/dashboard
                
                Best regards,
                The Multimodal Comparator Team
                """
            elif user_type == UserType.STUDENT:
                body = f"""
                Welcome {username},
                
                Your Multimodal Comparator student account has been verified!
                
                You have access to:
                - Educational comparison tools
                - Student resources and tutorials
                - Academic pricing
                - Community support
                
                Start learning: https://app.multimodalcomparator.com/dashboard
                
                Best regards,
                The Multimodal Comparator Team
                """
            else:
                body = f"""
                Welcome {username},
                
                Your Multimodal Comparator account is now active!
                
                Start comparing files: https://app.multimodalcomparator.com/dashboard
                
                Best regards,
                The Multimodal Comparator Team
                """
            
            return self._send_email(user_email, subject, body)
            
        except Exception as e:
            logger.error(f"Failed to send welcome email: {e}")
            return False
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Send email via SMTP"""
        # In development, just log the email
        logger.info(f"EMAIL TO: {to_email}")
        logger.info(f"SUBJECT: {subject}")
        logger.info(f"BODY: {body}")
        return True
        
        # Production email sending would be implemented here
        # try:
        #     msg = MimeMultipart()
        #     msg['From'] = self.sender_email
        #     msg['To'] = to_email
        #     msg['Subject'] = subject
        #     
        #     msg.attach(MimeText(body, 'plain'))
        #     
        #     with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
        #         server.starttls()
        #         server.login(self.sender_email, self.sender_password)
        #         server.send_message(msg)
        #     
        #     return True
        # except Exception as e:
        #     logger.error(f"SMTP error: {e}")
        #     return False

class UserManager:
    """Main user management service"""
    
    def __init__(self):
        self.validator = UserValidator()
        self.password_manager = PasswordManager()
        self.auth_manager = AuthenticationManager("default_secret_key_change_in_production")
        self.subscription_manager = SubscriptionManager()
        self.security_monitor = SecurityMonitor()
        self.encryption_service = EncryptionService()
        self.email_service = EmailService()
        
        # In-memory storage (replace with database in production)
        self.users: Dict[str, UserProfile] = {}
        self.username_to_id: Dict[str, str] = {}
        self.email_to_id: Dict[str, str] = {}
        self.password_hashes: Dict[str, str] = {}
    
    def register_user(self, registration_data: RegistrationData, ip_address: str = None) -> Tuple[bool, str, Optional[str]]:
        """Register a new user"""
        try:
            # Validate input
            valid, errors = self.validator.validate_registration(registration_data)
            if not valid:
                self.security_monitor.log_event(
                    SecurityEventType.REGISTRATION,
                    ip_address=ip_address,
                    result="validation_failed",
                    details={'errors': errors}
                )
                return False, "Validation failed: " + "; ".join(errors), None
            
            # Check if username or email already exists
            if registration_data.username.lower() in self.username_to_id:
                return False, "Username already exists", None
            
            if registration_data.email.lower() in self.email_to_id:
                return False, "Email already registered", None
            
            # Create user profile
            user_id = secrets.token_urlsafe(16)
            user_type = UserType(registration_data.user_type)
            
            # Determine user role based on type
            if user_type == UserType.DOCTOR:
                user_role = UserRole.DOCTOR
            elif user_type == UserType.STUDENT:
                user_role = UserRole.STUDENT
            else:
                user_role = UserRole.USER
            
            # Generate verification token
            verification_token = secrets.token_urlsafe(32)
            verification_expires = datetime.utcnow() + timedelta(hours=24)
            
            user_profile = UserProfile(
                user_id=user_id,
                username=registration_data.username,
                email=registration_data.email,
                user_type=user_type,
                user_role=user_role,
                account_status=AccountStatus.PENDING_VERIFICATION,
                created_at=datetime.utcnow(),
                first_name=registration_data.first_name,
                last_name=registration_data.last_name,
                organization=registration_data.organization,
                phone=registration_data.phone,
                license_number=registration_data.license_number,
                institution=registration_data.institution,
                verification_token=verification_token,
                verification_expires=verification_expires
            )
            
            # Hash password
            password_hash = self.password_manager.hash_password(registration_data.password)
            
            # Store user data (encrypt sensitive fields)
            encrypted_profile_data = self.encryption_service.encrypt_user_document(user_profile.to_dict())
            
            # Save to storage
            self.users[user_id] = user_profile
            self.username_to_id[registration_data.username.lower()] = user_id
            self.email_to_id[registration_data.email.lower()] = user_id
            self.password_hashes[user_id] = password_hash
            
            # Create default subscription
            if user_type == UserType.DOCTOR:
                # Doctors get Professional tier trial
                self.subscription_manager.create_subscription(user_id, SubscriptionTier.PROFESSIONAL)
            elif user_type == UserType.STUDENT:
                # Students get Basic tier
                self.subscription_manager.create_subscription(user_id, SubscriptionTier.BASIC)
            else:
                # General users get Free tier
                self.subscription_manager.create_subscription(user_id, SubscriptionTier.FREE)
            
            # Send verification email
            email_sent = self.email_service.send_verification_email(
                registration_data.email,
                registration_data.username,
                verification_token
            )
            
            # Log successful registration
            self.security_monitor.log_event(
                SecurityEventType.REGISTRATION,
                user_id=user_id,
                username=registration_data.username,
                ip_address=ip_address,
                result="success",
                details={
                    'user_type': user_type.value,
                    'email_sent': email_sent
                }
            )
            
            logger.info(f"User registered successfully: {registration_data.username} ({user_type.value})")
            
            return True, "Registration successful. Please check your email to verify your account.", user_id
            
        except Exception as e:
            logger.error(f"Registration failed: {e}")
            self.security_monitor.log_event(
                SecurityEventType.SYSTEM_ERROR,
                ip_address=ip_address,
                result="registration_error",
                details={'error': str(e)}
            )
            return False, "Registration failed due to system error", None
    
    def verify_email(self, verification_token: str, ip_address: str = None) -> Tuple[bool, str]:
        """Verify user email with token"""
        try:
            # Find user by verification token
            user_profile = None
            for user in self.users.values():
                if user.verification_token == verification_token:
                    user_profile = user
                    break
            
            if not user_profile:
                self.security_monitor.log_event(
                    SecurityEventType.SECURITY_VIOLATION,
                    ip_address=ip_address,
                    result="invalid_verification_token",
                    threat_level=ThreatLevel.MEDIUM
                )
                return False, "Invalid verification token"
            
            # Check if token is expired
            if user_profile.verification_expires < datetime.utcnow():
                self.security_monitor.log_event(
                    SecurityEventType.SECURITY_VIOLATION,
                    user_id=user_profile.user_id,
                    username=user_profile.username,
                    ip_address=ip_address,
                    result="expired_verification_token"
                )
                return False, "Verification token has expired"
            
            # Activate account
            user_profile.account_status = AccountStatus.ACTIVE
            user_profile.verified_at = datetime.utcnow()
            user_profile.verification_token = None
            user_profile.verification_expires = None
            
            # Send welcome email
            self.email_service.send_welcome_email(
                user_profile.email,
                user_profile.username,
                user_profile.user_type
            )
            
            # Log successful verification
            self.security_monitor.log_event(
                SecurityEventType.REGISTRATION,
                user_id=user_profile.user_id,
                username=user_profile.username,
                ip_address=ip_address,
                result="email_verified"
            )
            
            logger.info(f"Email verified for user: {user_profile.username}")
            
            return True, "Email verified successfully. Your account is now active."
            
        except Exception as e:
            logger.error(f"Email verification failed: {e}")
            return False, "Verification failed due to system error"
    
    def login_user(self, username_or_email: str, password: str, ip_address: str = None, user_agent: str = None) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Authenticate user login"""
        try:
            # Find user
            username_or_email = username_or_email.strip().lower()
            user_id = self.username_to_id.get(username_or_email) or self.email_to_id.get(username_or_email)
            
            if not user_id:
                self.security_monitor.log_event(
                    SecurityEventType.LOGIN_FAILURE,
                    username=username_or_email,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    result="user_not_found"
                )
                return False, "Invalid username or password", None
            
            user_profile = self.users[user_id]
            
            # Check if account is locked
            if user_profile.locked_until and user_profile.locked_until > datetime.utcnow():
                self.security_monitor.log_event(
                    SecurityEventType.LOGIN_FAILURE,
                    user_id=user_id,
                    username=user_profile.username,
                    ip_address=ip_address,
                    result="account_locked"
                )
                return False, "Account is temporarily locked due to failed login attempts", None
            
            # Check account status
            if user_profile.account_status != AccountStatus.ACTIVE:
                self.security_monitor.log_event(
                    SecurityEventType.LOGIN_FAILURE,
                    user_id=user_id,
                    username=user_profile.username,
                    ip_address=ip_address,
                    result=f"account_status_{user_profile.account_status.value}"
                )
                
                if user_profile.account_status == AccountStatus.PENDING_VERIFICATION:
                    return False, "Please verify your email address before logging in", None
                else:
                    return False, "Account is not active", None
            
            # Verify password
            password_hash = self.password_hashes.get(user_id)
            if not password_hash or not self.password_manager.verify_password(password, password_hash):
                # Increment failed login attempts
                user_profile.failed_login_attempts += 1
                
                # Lock account after 5 failed attempts
                if user_profile.failed_login_attempts >= 5:
                    user_profile.locked_until = datetime.utcnow() + timedelta(minutes=30)
                    user_profile.account_status = AccountStatus.LOCKED
                    
                    self.security_monitor.log_event(
                        SecurityEventType.ACCOUNT_LOCKED,
                        user_id=user_id,
                        username=user_profile.username,
                        ip_address=ip_address,
                        threat_level=ThreatLevel.HIGH,
                        details={'failed_attempts': user_profile.failed_login_attempts}
                    )
                
                self.security_monitor.log_event(
                    SecurityEventType.LOGIN_FAILURE,
                    user_id=user_id,
                    username=user_profile.username,
                    ip_address=ip_address,
                    result="invalid_password",
                    details={'failed_attempts': user_profile.failed_login_attempts}
                )
                
                return False, "Invalid username or password", None
            
            # Successful login
            user_profile.failed_login_attempts = 0
            user_profile.last_login = datetime.utcnow()
            user_profile.locked_until = None
            
            if user_profile.account_status == AccountStatus.LOCKED:
                user_profile.account_status = AccountStatus.ACTIVE
            
            # Create security context
            security_context = SecurityContext(
                user_id=user_id,
                username=user_profile.username,
                user_role=user_profile.user_role,
                authenticated=True,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            # Generate session token
            session_data = self.auth_manager.create_session(security_context)
            
            # Log successful login
            self.security_monitor.log_event(
                SecurityEventType.LOGIN_SUCCESS,
                user_id=user_id,
                username=user_profile.username,
                ip_address=ip_address,
                user_agent=user_agent,
                session_id=session_data.get('session_id'),
                result="success"
            )
            
            logger.info(f"User logged in successfully: {user_profile.username}")
            
            return True, "Login successful", {
                'user': user_profile.to_dict(),
                'session': session_data,
                'subscription': self.subscription_manager.get_usage_stats(user_id)
            }
            
        except Exception as e:
            logger.error(f"Login failed: {e}")
            self.security_monitor.log_event(
                SecurityEventType.SYSTEM_ERROR,
                ip_address=ip_address,
                result="login_error",
                details={'error': str(e)}
            )
            return False, "Login failed due to system error", None
    
    def request_password_reset(self, email: str, ip_address: str = None) -> Tuple[bool, str]:
        """Request password reset"""
        try:
            email = email.strip().lower()
            user_id = self.email_to_id.get(email)
            
            if not user_id:
                # Don't reveal that email doesn't exist
                logger.warning(f"Password reset requested for non-existent email: {email}")
                return True, "If the email exists, a password reset link has been sent"
            
            user_profile = self.users[user_id]
            
            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            reset_expires = datetime.utcnow() + timedelta(hours=1)
            
            user_profile.password_reset_token = reset_token
            user_profile.password_reset_expires = reset_expires
            
            # Send reset email
            email_sent = self.email_service.send_password_reset_email(
                email,
                user_profile.username,
                reset_token
            )
            
            # Log password reset request
            self.security_monitor.log_event(
                SecurityEventType.PASSWORD_RESET,
                user_id=user_id,
                username=user_profile.username,
                ip_address=ip_address,
                result="reset_requested",
                details={'email_sent': email_sent}
            )
            
            logger.info(f"Password reset requested for user: {user_profile.username}")
            
            return True, "Password reset link has been sent to your email"
            
        except Exception as e:
            logger.error(f"Password reset request failed: {e}")
            return False, "Password reset request failed"
    
    def reset_password(self, reset_token: str, new_password: str, ip_address: str = None) -> Tuple[bool, str]:
        """Reset password with token"""
        try:
            # Validate new password
            password_valid, password_errors = self.validator.input_validator.validate_password(new_password)
            if not password_valid:
                return False, "Password validation failed: " + "; ".join(password_errors)
            
            # Find user by reset token
            user_profile = None
            for user in self.users.values():
                if user.password_reset_token == reset_token:
                    user_profile = user
                    break
            
            if not user_profile:
                self.security_monitor.log_event(
                    SecurityEventType.SECURITY_VIOLATION,
                    ip_address=ip_address,
                    result="invalid_reset_token",
                    threat_level=ThreatLevel.MEDIUM
                )
                return False, "Invalid or expired reset token"
            
            # Check if token is expired
            if user_profile.password_reset_expires < datetime.utcnow():
                self.security_monitor.log_event(
                    SecurityEventType.SECURITY_VIOLATION,
                    user_id=user_profile.user_id,
                    username=user_profile.username,
                    ip_address=ip_address,
                    result="expired_reset_token"
                )
                return False, "Reset token has expired"
            
            # Update password
            new_password_hash = self.password_manager.hash_password(new_password)
            self.password_hashes[user_profile.user_id] = new_password_hash
            
            # Clear reset token
            user_profile.password_reset_token = None
            user_profile.password_reset_expires = None
            
            # Reset failed login attempts and unlock account
            user_profile.failed_login_attempts = 0
            user_profile.locked_until = None
            if user_profile.account_status == AccountStatus.LOCKED:
                user_profile.account_status = AccountStatus.ACTIVE
            
            # Log successful password reset
            self.security_monitor.log_event(
                SecurityEventType.PASSWORD_RESET,
                user_id=user_profile.user_id,
                username=user_profile.username,
                ip_address=ip_address,
                result="password_reset_success"
            )
            
            logger.info(f"Password reset successfully for user: {user_profile.username}")
            
            return True, "Password has been reset successfully"
            
        except Exception as e:
            logger.error(f"Password reset failed: {e}")
            return False, "Password reset failed"
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Get user profile by ID"""
        return self.users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[UserProfile]:
        """Get user profile by username"""
        user_id = self.username_to_id.get(username.lower())
        return self.users.get(user_id) if user_id else None

# Global user manager instance
user_manager = UserManager()