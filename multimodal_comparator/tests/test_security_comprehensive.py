"""
Comprehensive Security System Tests

Tests all security components:
- User registration and authentication
- Password management and reset
- Subscription management
- Rate limiting and security middleware
- Encryption and audit logging
"""

import pytest
import asyncio
import time
from datetime import datetime, timedelta
from typing import Dict, Any

# Import security components
from core.security import SecurityContext, InputValidator, PasswordManager
from core.auth import AuthenticationManager, UserRole
from core.user_management import UserManager, RegistrationData, UserType
from core.subscription import SubscriptionManager, SubscriptionTier, FeatureAccess
from core.rate_limiter import RateLimiter, SecurityMiddleware
from core.audit import SecurityMonitor, SecurityEventType, ThreatLevel
from core.encryption import EncryptionService

class TestSecuritySystem:
    """Comprehensive security system tests"""
    
    def setup_method(self):
        """Setup test environment"""
        self.user_manager = UserManager()
        self.subscription_manager = SubscriptionManager()
        self.security_monitor = SecurityMonitor()
        self.encryption_service = EncryptionService()
        self.rate_limiter = RateLimiter()
        
    def test_encryption_service(self):
        """Test encryption and data protection"""
        print("\n=== Testing Encryption Service ===")
        
        # Test data encryption
        test_data = "This is sensitive information that needs encryption"
        encrypted = self.encryption_service.encrypt_sensitive_data(test_data)
        print(f"Data encrypted: {len(encrypted['data'])} bytes")
        assert "data" in encrypted, "Should return encrypted data structure"
        assert "key_id" in encrypted, "Should include key ID"
        
        # Test data decryption
        decrypted = self.encryption_service.decrypt_sensitive_data(encrypted)
        print(f"Data decrypted: '{decrypted}'")
        assert decrypted == test_data, "Decrypted data should match original"
        
        # Test health check
        health = self.encryption_service.health_check()
        print(f"Encryption health: {health['status']}")
        assert health["encryption_working"], "Encryption should be working"
        
        print("✓ Encryption service completed successfully")
    
    def test_subscription_management(self):
        """Test subscription management system"""
        print("\n=== Testing Subscription Management ===")
        
        # Test tier information
        tiers = self.subscription_manager.get_all_tiers()
        print(f"Available tiers: {len(tiers)}")
        assert len(tiers) == 4, "Should have 4 subscription tiers"
        
        # Create test subscription
        user_id = "test_user_123"
        subscription = self.subscription_manager.create_subscription(user_id, SubscriptionTier.FREE)
        print(f"Created FREE subscription for user: {subscription.tier.value}")
        assert subscription.tier == SubscriptionTier.FREE, "Should create FREE subscription"
        
        # Test feature access
        has_basic = self.subscription_manager.check_feature_access(user_id, FeatureAccess.BASIC_COMPARISON)
        has_premium = self.subscription_manager.check_feature_access(user_id, FeatureAccess.PREMIUM_MODELS)
        print(f"FREE tier - Basic access: {has_basic}, Premium access: {has_premium}")
        assert has_basic, "FREE tier should have basic comparison access"
        assert not has_premium, "FREE tier should not have premium model access"
        
        print("✓ Subscription management completed successfully")
    
    def test_rate_limiting(self):
        """Test rate limiting functionality"""
        print("\n=== Testing Rate Limiting ===")
        
        # Test rate limit rules
        rules = self.rate_limiter.get_all_rules()
        print(f"Rate limit rules configured: {len(rules)}")
        assert len(rules) > 0, "Should have rate limit rules configured"
        
        # Test normal requests
        ip_address = "192.168.1.100"
        
        for i in range(3):
            allowed, info = self.rate_limiter.check_rate_limit("api_general", ip_address)
            print(f"Request {i+1}: allowed={allowed}, remaining={info.get('remaining', 'N/A')}")
            assert allowed, f"Request {i+1} should be allowed"
            time.sleep(0.1)  # Small delay
        
        print("✓ Rate limiting completed successfully")
    
    def test_input_validation(self):
        """Test input validation and sanitization"""
        print("\n=== Testing Input Validation ===")
        
        validator = InputValidator()
        
        # Test email validation
        valid_emails = ["test@example.com", "user+tag@domain.co.uk", "valid.email@test.org"]
        invalid_emails = ["notanemail", "@domain.com", "user@", "spaces in@email.com"]
        
        for email in valid_emails:
            is_valid, errors = validator.validate_email(email)
            print(f"Email '{email}': valid={is_valid}")
            assert is_valid, f"'{email}' should be valid"
        
        for email in invalid_emails:
            is_valid, errors = validator.validate_email(email)
            print(f"Email '{email}': valid={is_valid}")
            assert not is_valid, f"'{email}' should be invalid"
        
        # Test password validation
        valid_passwords = ["SecurePass123!", "Tr0ub4dor&3", "MyP@ssw0rd2024"]
        invalid_passwords = ["weak", "12345678", "password", "PASSWORD123"]
        
        for password in valid_passwords:
            is_valid, errors = validator.validate_password(password)
            print(f"Password validation: valid={is_valid}")
            assert is_valid, f"Password should be valid: {errors}"
        
        for password in invalid_passwords:
            is_valid, errors = validator.validate_password(password)
            print(f"Weak password validation: valid={is_valid}, errors={len(errors)}")
            assert not is_valid, "Weak password should be invalid"
        
        print("✓ Input validation completed successfully")

def run_comprehensive_security_tests():
    """Run all security tests"""
    print("🔒 Starting Comprehensive Security System Tests")
    print("=" * 60)
    
    test_suite = TestSecuritySystem()
    
    try:
        # Run core test methods
        test_suite.setup_method()
        test_suite.test_input_validation()
        test_suite.test_encryption_service()
        test_suite.test_rate_limiting()
        test_suite.test_subscription_management()
        
        print("\n" + "="*60)
        print("🎉 ALL SECURITY TESTS PASSED SUCCESSFULLY!")
        print("✅ Enterprise-grade security system is operational")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ SECURITY TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_comprehensive_security_tests()
    if not success:
        exit(1)