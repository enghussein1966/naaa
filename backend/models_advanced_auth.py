"""
Advanced Authentication Models
Includes OAuth, SMS, and messaging system
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()


class AuthProvider(enum.Enum):
    """Authentication provider types"""
    EMAIL = "email"
    GMAIL = "gmail"
    YAHOO = "yahoo"
    GITHUB = "github"
    PHONE = "phone"


class MessageType(enum.Enum):
    """Message types"""
    SMS = "sms"
    EMAIL = "email"
    NOTIFICATION = "notification"


class MessageStatus(enum.Enum):
    """Message status"""
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    READ = "read"


class User(Base):
    """Enhanced User model with multiple auth methods"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=True, index=True)
    phone_number = Column(String(20), unique=True, nullable=True, index=True)
    country_code = Column(String(5), nullable=True)  # e.g., "+966", "+1"
    country_name = Column(String(100), nullable=True)  # e.g., "Saudi Arabia"
    
    # Password (for email/phone registration)
    hashed_password = Column(String(255), nullable=True)
    
    # Profile
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    oauth_accounts = relationship("OAuthAccount", back_populates="user", cascade="all, delete-orphan")
    phone_verifications = relationship("PhoneVerification", back_populates="user", cascade="all, delete-orphan")
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
    login_history = relationship("LoginHistory", back_populates="user", cascade="all, delete-orphan")


class OAuthAccount(Base):
    """OAuth account linking"""
    __tablename__ = "oauth_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # OAuth Provider
    provider = Column(Enum(AuthProvider), nullable=False)  # gmail, yahoo, github
    provider_user_id = Column(String(255), nullable=False)  # ID from provider
    provider_email = Column(String(255), nullable=True)
    
    # OAuth Tokens
    access_token = Column(Text, nullable=True)
    refresh_token = Column(Text, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
    
    # Profile data from provider
    profile_data = Column(Text, nullable=True)  # JSON string
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="oauth_accounts")
    
    # Unique constraint: one provider account per user
    __table_args__ = (
        {'mysql_engine': 'InnoDB', 'mysql_charset': 'utf8mb4'},
    )


class PhoneVerification(Base):
    """Phone number verification with OTP"""
    __tablename__ = "phone_verifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    
    # Phone details
    phone_number = Column(String(20), nullable=False, index=True)
    country_code = Column(String(5), nullable=False)
    country_name = Column(String(100), nullable=False)
    
    # OTP
    otp_code = Column(String(10), nullable=False)
    otp_expires_at = Column(DateTime, nullable=False)
    
    # Status
    is_verified = Column(Boolean, default=False)
    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="phone_verifications")


class Message(Base):
    """Messages (SMS, Email, Notifications)"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Sender and Receiver
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    receiver_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Message details
    message_type = Column(Enum(MessageType), nullable=False)
    subject = Column(String(500), nullable=True)  # For emails
    body = Column(Text, nullable=False)
    
    # For SMS
    phone_number = Column(String(20), nullable=True)
    
    # For Email
    email_address = Column(String(255), nullable=True)
    
    # Status
    status = Column(Enum(MessageStatus), default=MessageStatus.PENDING)
    error_message = Column(Text, nullable=True)
    
    # Delivery tracking
    sent_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    read_at = Column(DateTime, nullable=True)
    
    # Provider details
    provider_message_id = Column(String(255), nullable=True)  # ID from SMS/Email provider
    provider_name = Column(String(100), nullable=True)  # e.g., "Twilio", "SendGrid"
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_messages")


class LoginHistory(Base):
    """Track user login history"""
    __tablename__ = "login_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Login details
    auth_provider = Column(Enum(AuthProvider), nullable=False)
    ip_address = Column(String(45), nullable=True)  # IPv6 support
    user_agent = Column(String(500), nullable=True)
    device_info = Column(Text, nullable=True)  # JSON string
    
    # Location
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    
    # Status
    success = Column(Boolean, default=True)
    failure_reason = Column(String(255), nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="login_history")


class Country(Base):
    """Country codes for phone registration"""
    __tablename__ = "countries"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Country details
    name = Column(String(100), nullable=False, unique=True)
    name_ar = Column(String(100), nullable=True)  # Arabic name
    code = Column(String(5), nullable=False, unique=True)  # e.g., "+966"
    iso_code = Column(String(2), nullable=False)  # e.g., "SA"
    flag_emoji = Column(String(10), nullable=True)  # e.g., "🇸🇦"
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)


class SMSProvider(Base):
    """SMS provider configuration"""
    __tablename__ = "sms_providers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Provider details
    name = Column(String(100), nullable=False, unique=True)  # e.g., "Twilio", "Nexmo"
    api_key = Column(String(500), nullable=False)
    api_secret = Column(String(500), nullable=True)
    sender_id = Column(String(50), nullable=True)
    
    # Configuration
    endpoint_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)  # Higher priority used first
    
    # Limits
    daily_limit = Column(Integer, nullable=True)
    monthly_limit = Column(Integer, nullable=True)
    
    # Usage tracking
    messages_sent_today = Column(Integer, default=0)
    messages_sent_month = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class EmailProvider(Base):
    """Email provider configuration"""
    __tablename__ = "email_providers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Provider details
    name = Column(String(100), nullable=False, unique=True)  # e.g., "SendGrid", "Mailgun"
    api_key = Column(String(500), nullable=False)
    from_email = Column(String(255), nullable=False)
    from_name = Column(String(255), nullable=True)
    
    # SMTP Configuration (optional)
    smtp_host = Column(String(255), nullable=True)
    smtp_port = Column(Integer, nullable=True)
    smtp_username = Column(String(255), nullable=True)
    smtp_password = Column(String(500), nullable=True)
    smtp_use_tls = Column(Boolean, default=True)
    
    # Configuration
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)
    
    # Limits
    daily_limit = Column(Integer, nullable=True)
    monthly_limit = Column(Integer, nullable=True)
    
    # Usage tracking
    emails_sent_today = Column(Integer, default=0)
    emails_sent_month = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class OAuthConfig(Base):
    """OAuth provider configuration"""
    __tablename__ = "oauth_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Provider details
    provider = Column(Enum(AuthProvider), nullable=False, unique=True)
    client_id = Column(String(500), nullable=False)
    client_secret = Column(String(500), nullable=False)
    
    # OAuth URLs
    authorization_url = Column(String(500), nullable=False)
    token_url = Column(String(500), nullable=False)
    userinfo_url = Column(String(500), nullable=True)
    
    # Scopes
    scopes = Column(Text, nullable=False)  # Comma-separated
    
    # Configuration
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
