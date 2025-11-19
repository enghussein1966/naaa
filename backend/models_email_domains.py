"""
Email Domain Management Models
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum as SQLEnum
from sqlalchemy.sql import func
from datetime import datetime
import enum

from .database import Base


class DomainType(str, enum.Enum):
    """Domain type enum"""
    BLOCKED = "blocked"
    ALLOWED = "allowed"
    SUSPICIOUS = "suspicious"


class DomainCategory(str, enum.Enum):
    """Domain category enum"""
    TEMPORARY = "temporary"  # بريد مؤقت
    DISPOSABLE = "disposable"  # بريد يمكن التخلص منه
    SPAM = "spam"  # بريد spam
    UNOFFICIAL = "unofficial"  # غير رسمي
    OFFICIAL = "official"  # رسمي
    EDUCATIONAL = "educational"  # تعليمي
    GOVERNMENTAL = "governmental"  # حكومي
    CORPORATE = "corporate"  # شركات
    UNKNOWN = "unknown"  # غير معروف


class EmailDomain(Base):
    """Email domain management"""
    __tablename__ = "email_domains"
    
    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String(255), unique=True, nullable=False, index=True)
    domain_type = Column(SQLEnum(DomainType), nullable=False, index=True)
    category = Column(SQLEnum(DomainCategory), default=DomainCategory.UNKNOWN)
    
    # معلومات إضافية
    description = Column(Text, nullable=True)
    description_ar = Column(Text, nullable=True)
    reason = Column(Text, nullable=True)  # سبب الحظر أو السماح
    
    # إحصائيات
    usage_count = Column(Integer, default=0)  # عدد مرات الاستخدام
    blocked_attempts = Column(Integer, default=0)  # عدد محاولات الاستخدام المحظورة
    
    # حالة
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)  # أولوية التحقق
    
    # تواريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<EmailDomain(domain='{self.domain}', type='{self.domain_type}')>"


class EmailDomainTLD(Base):
    """Top-Level Domain (TLD) management"""
    __tablename__ = "email_domain_tlds"
    
    id = Column(Integer, primary_key=True, index=True)
    tld = Column(String(50), unique=True, nullable=False, index=True)  # مثل: com, org, iq
    tld_type = Column(SQLEnum(DomainType), nullable=False, index=True)
    
    # معلومات
    name = Column(String(255), nullable=True)  # اسم الامتداد
    name_ar = Column(String(255), nullable=True)
    country_code = Column(String(2), nullable=True)  # رمز الدولة (ISO)
    description = Column(Text, nullable=True)
    
    # إحصائيات
    usage_count = Column(Integer, default=0)
    blocked_attempts = Column(Integer, default=0)
    
    # حالة
    is_active = Column(Boolean, default=True)
    
    # تواريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<EmailDomainTLD(tld='.{self.tld}', type='{self.tld_type}')>"


class BlockedEmailAttempt(Base):
    """Log of blocked email registration attempts"""
    __tablename__ = "blocked_email_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, index=True)
    domain = Column(String(255), nullable=False, index=True)
    tld = Column(String(50), nullable=True)
    
    # سبب الحظر
    block_reason = Column(String(100), nullable=False)  # blocked_domain, blocked_tld, suspicious_domain
    block_message = Column(Text, nullable=True)
    
    # معلومات الطلب
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    endpoint = Column(String(255), nullable=True)  # API endpoint that was called
    
    # تاريخ
    attempted_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<BlockedEmailAttempt(email='{self.email}', reason='{self.block_reason}')>"
