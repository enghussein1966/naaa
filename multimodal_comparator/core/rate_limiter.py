"""
Rate Limiting and Security Middleware
نظام الحد من المعدل والوسائط الأمنية

Advanced rate limiting, DDoS protection, and security middleware
for the multimodal comparator application.
"""

import time
import asyncio
import logging
import hashlib
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict, deque
import threading
import ipaddress
from urllib.parse import urlparse
import re

from .security import SecurityContext, SecurityLevel, SecurityEvent

logger = logging.getLogger(__name__)

class RateLimitType(Enum):
    """Rate limit types"""
    REQUESTS_PER_MINUTE = "requests_per_minute"
    REQUESTS_PER_HOUR = "requests_per_hour"
    REQUESTS_PER_DAY = "requests_per_day"
    BANDWIDTH_PER_SECOND = "bandwidth_per_second"
    CONCURRENT_CONNECTIONS = "concurrent_connections"

class SecurityHeaderType(Enum):
    """Security header types"""
    CONTENT_SECURITY_POLICY = "Content-Security-Policy"
    X_FRAME_OPTIONS = "X-Frame-Options"
    X_CONTENT_TYPE_OPTIONS = "X-Content-Type-Options"
    X_XSS_PROTECTION = "X-XSS-Protection"
    STRICT_TRANSPORT_SECURITY = "Strict-Transport-Security"
    REFERRER_POLICY = "Referrer-Policy"
    PERMISSIONS_POLICY = "Permissions-Policy"

@dataclass
class RateLimitRule:
    """Rate limiting rule"""
    name: str
    limit_type: RateLimitType
    limit: int
    window_seconds: int
    burst_allowance: int = 0
    scope: str = "ip"  # ip, user, global
    exempt_roles: List[str] = field(default_factory=list)

@dataclass
class RateLimitState:
    """Rate limit state tracking"""
    requests: deque = field(default_factory=deque)
    last_request: float = 0
    total_requests: int = 0
    burst_used: int = 0

class RateLimiter:
    """Advanced rate limiting system"""
    
    def __init__(self):
        self.rules: Dict[str, RateLimitRule] = {}
        self.state_tracker: Dict[str, Dict[str, RateLimitState]] = defaultdict(dict)
        self.whitelist: set = set()
        self.blacklist: set = set()
        self._lock = threading.RLock()
        self._cleanup_thread = threading.Thread(target=self._cleanup_old_entries, daemon=True)
        self._cleanup_thread.start()
        
        # Setup default rules
        self._setup_default_rules()
    
    def _setup_default_rules(self):
        """Setup default rate limiting rules"""
        
        # API requests per minute
        self.add_rule(RateLimitRule(
            name="api_requests_per_minute",
            limit_type=RateLimitType.REQUESTS_PER_MINUTE,
            limit=60,
            window_seconds=60,
            burst_allowance=10,
            scope="ip"
        ))
        
        # Login attempts per hour
        self.add_rule(RateLimitRule(
            name="login_attempts_per_hour",
            limit_type=RateLimitType.REQUESTS_PER_HOUR,
            limit=20,
            window_seconds=3600,
            burst_allowance=5,
            scope="ip"
        ))
        
        # File uploads per day
        self.add_rule(RateLimitRule(
            name="file_uploads_per_day",
            limit_type=RateLimitType.REQUESTS_PER_DAY,
            limit=100,
            window_seconds=86400,
            burst_allowance=20,
            scope="user",
            exempt_roles=["premium_user", "doctor", "admin"]
        ))
        
        # Global API rate limit
        self.add_rule(RateLimitRule(
            name="global_api_limit",
            limit_type=RateLimitType.REQUESTS_PER_MINUTE,
            limit=10000,
            window_seconds=60,
            scope="global"
        ))
    
    def add_rule(self, rule: RateLimitRule):
        """Add rate limiting rule"""
        with self._lock:
            self.rules[rule.name] = rule
    
    def add_to_whitelist(self, ip_or_range: str):
        """Add IP or IP range to whitelist"""
        with self._lock:
            self.whitelist.add(ip_or_range)
    
    def add_to_blacklist(self, ip_or_range: str):
        """Add IP or IP range to blacklist"""
        with self._lock:
            self.blacklist.add(ip_or_range)
    
    def check_rate_limit(self, rule_name: str, identifier: str, 
                        context: SecurityContext = None) -> Tuple[bool, Dict[str, Any]]:
        """Check if request is within rate limit"""
        
        # Check blacklist first
        if context and self._is_blacklisted(context.ip_address):
            return False, {"reason": "IP blacklisted", "retry_after": None}
        
        # Check whitelist
        if context and self._is_whitelisted(context.ip_address):
            return True, {"remaining": float('inf'), "reset_time": None}
        
        rule = self.rules.get(rule_name)
        if not rule:
            return True, {"reason": "No rule found"}
        
        # Check role exemptions
        if (context and context.user_role and 
            context.user_role.value in rule.exempt_roles):
            return True, {"reason": "Role exempt", "remaining": float('inf')}
        
        with self._lock:
            # Get state for this rule and identifier
            if rule_name not in self.state_tracker[identifier]:
                self.state_tracker[identifier][rule_name] = RateLimitState()
            
            state = self.state_tracker[identifier][rule_name]
            current_time = time.time()
            
            # Clean old requests outside window
            window_start = current_time - rule.window_seconds
            while state.requests and state.requests[0] < window_start:
                state.requests.popleft()
            
            # Check if limit exceeded
            current_count = len(state.requests)
            
            # Check burst allowance
            time_since_last = current_time - state.last_request
            if time_since_last > 1.0:  # Reset burst if more than 1 second
                state.burst_used = 0
            
            available_burst = rule.burst_allowance - state.burst_used
            effective_limit = rule.limit + max(0, available_burst)
            
            if current_count >= effective_limit:
                # Calculate retry after
                if state.requests:
                    retry_after = rule.window_seconds - (current_time - state.requests[0])
                else:
                    retry_after = rule.window_seconds
                
                return False, {
                    "reason": "Rate limit exceeded",
                    "limit": rule.limit,
                    "remaining": 0,
                    "reset_time": current_time + retry_after,
                    "retry_after": max(1, int(retry_after))
                }
            
            # Allow request
            state.requests.append(current_time)
            state.last_request = current_time
            state.total_requests += 1
            
            # Track burst usage
            if current_count > rule.limit:
                state.burst_used += 1
            
            remaining = effective_limit - len(state.requests)
            next_reset = window_start + rule.window_seconds
            
            return True, {
                "limit": effective_limit,
                "remaining": remaining,
                "reset_time": next_reset,
                "total_requests": state.total_requests
            }
    
    def _is_whitelisted(self, ip_address: str) -> bool:
        """Check if IP is whitelisted"""
        if not ip_address:
            return False
        
        try:
            ip = ipaddress.ip_address(ip_address)
            for whitelist_entry in self.whitelist:
                try:
                    if '/' in whitelist_entry:
                        # IP range
                        network = ipaddress.ip_network(whitelist_entry, strict=False)
                        if ip in network:
                            return True
                    else:
                        # Single IP
                        if ip == ipaddress.ip_address(whitelist_entry):
                            return True
                except ValueError:
                    continue
        except ValueError:
            pass
        
        return False
    
    def _is_blacklisted(self, ip_address: str) -> bool:
        """Check if IP is blacklisted"""
        if not ip_address:
            return False
        
        try:
            ip = ipaddress.ip_address(ip_address)
            for blacklist_entry in self.blacklist:
                try:
                    if '/' in blacklist_entry:
                        # IP range
                        network = ipaddress.ip_network(blacklist_entry, strict=False)
                        if ip in network:
                            return True
                    else:
                        # Single IP
                        if ip == ipaddress.ip_address(blacklist_entry):
                            return True
                except ValueError:
                    continue
        except ValueError:
            pass
        
        return False
    
    def _cleanup_old_entries(self):
        """Background cleanup of old rate limit entries"""
        while True:
            try:
                current_time = time.time()
                cleanup_cutoff = current_time - (24 * 3600)  # 24 hours
                
                with self._lock:
                    for identifier in list(self.state_tracker.keys()):
                        for rule_name in list(self.state_tracker[identifier].keys()):
                            state = self.state_tracker[identifier][rule_name]
                            
                            # Remove old requests
                            while state.requests and state.requests[0] < cleanup_cutoff:
                                state.requests.popleft()
                            
                            # Remove empty states
                            if not state.requests and state.last_request < cleanup_cutoff:
                                del self.state_tracker[identifier][rule_name]
                        
                        # Remove empty identifiers
                        if not self.state_tracker[identifier]:
                            del self.state_tracker[identifier]
                
                time.sleep(3600)  # Cleanup every hour
                
            except Exception as e:
                logger.error(f"Rate limiter cleanup error: {e}")
                time.sleep(3600)

class SecurityHeadersManager:
    """Security headers management"""
    
    def __init__(self):
        self.default_headers = self._get_default_headers()
        self.custom_headers: Dict[str, str] = {}
    
    def _get_default_headers(self) -> Dict[str, str]:
        """Get default security headers"""
        return {
            SecurityHeaderType.CONTENT_SECURITY_POLICY.value: (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "font-src 'self' https:; "
                "connect-src 'self' https:; "
                "frame-ancestors 'none'; "
                "base-uri 'self'; "
                "form-action 'self'"
            ),
            SecurityHeaderType.X_FRAME_OPTIONS.value: "DENY",
            SecurityHeaderType.X_CONTENT_TYPE_OPTIONS.value: "nosniff",
            SecurityHeaderType.X_XSS_PROTECTION.value: "1; mode=block",
            SecurityHeaderType.STRICT_TRANSPORT_SECURITY.value: "max-age=31536000; includeSubDomains",
            SecurityHeaderType.REFERRER_POLICY.value: "strict-origin-when-cross-origin",
            SecurityHeaderType.PERMISSIONS_POLICY.value: (
                "geolocation=(), microphone=(), camera=(), "
                "fullscreen=(self), payment=()"
            )
        }
    
    def add_custom_header(self, name: str, value: str):
        """Add custom security header"""
        self.custom_headers[name] = value
    
    def get_headers(self, environment: str = "production") -> Dict[str, str]:
        """Get all security headers for environment"""
        headers = self.default_headers.copy()
        
        # Adjust headers based on environment
        if environment == "development":
            # Relax CSP for development
            headers[SecurityHeaderType.CONTENT_SECURITY_POLICY.value] = (
                "default-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "img-src 'self' data: https: http:; "
                "connect-src 'self' https: http: ws: wss:"
            )
            # Remove HSTS in development
            del headers[SecurityHeaderType.STRICT_TRANSPORT_SECURITY.value]
        
        # Add custom headers
        headers.update(self.custom_headers)
        
        return headers

class CORSManager:
    """CORS (Cross-Origin Resource Sharing) management"""
    
    def __init__(self):
        self.allowed_origins: set = set()
        self.allowed_methods: set = {"GET", "POST", "PUT", "DELETE", "OPTIONS"}
        self.allowed_headers: set = {
            "Content-Type", "Authorization", "X-Requested-With",
            "Accept", "Origin", "Cache-Control", "X-File-Name"
        }
        self.exposed_headers: set = {
            "Content-Length", "Content-Type", "X-Rate-Limit-Remaining",
            "X-Rate-Limit-Reset", "X-Total-Count"
        }
        self.allow_credentials = True
        self.max_age = 86400  # 24 hours
    
    def add_allowed_origin(self, origin: str):
        """Add allowed origin"""
        self.allowed_origins.add(origin)
    
    def is_origin_allowed(self, origin: str) -> bool:
        """Check if origin is allowed"""
        if not origin:
            return False
        
        # Check exact matches
        if origin in self.allowed_origins:
            return True
        
        # Check wildcard patterns
        for allowed_origin in self.allowed_origins:
            if self._match_origin_pattern(origin, allowed_origin):
                return True
        
        return False
    
    def _match_origin_pattern(self, origin: str, pattern: str) -> bool:
        """Match origin against pattern with wildcards"""
        if pattern == "*":
            return True
        
        if "*" in pattern:
            # Convert pattern to regex
            regex_pattern = pattern.replace("*", ".*")
            return bool(re.match(f"^{regex_pattern}$", origin))
        
        return origin == pattern
    
    def get_cors_headers(self, origin: str, request_method: str = None) -> Dict[str, str]:
        """Get CORS headers for request"""
        headers = {}
        
        if self.is_origin_allowed(origin):
            headers["Access-Control-Allow-Origin"] = origin
        
        if self.allow_credentials:
            headers["Access-Control-Allow-Credentials"] = "true"
        
        headers["Access-Control-Allow-Methods"] = ", ".join(self.allowed_methods)
        headers["Access-Control-Allow-Headers"] = ", ".join(self.allowed_headers)
        headers["Access-Control-Expose-Headers"] = ", ".join(self.exposed_headers)
        headers["Access-Control-Max-Age"] = str(self.max_age)
        
        return headers

class SecurityMiddleware:
    """Comprehensive security middleware"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.rate_limiter = RateLimiter()
        self.headers_manager = SecurityHeadersManager()
        self.cors_manager = CORSManager()
        self.security_events: List[SecurityEvent] = []
        self.threat_patterns = self._load_threat_patterns()
        
        # Setup from config
        self._setup_from_config()
    
    def _setup_from_config(self):
        """Setup middleware from configuration"""
        if "allowed_origins" in self.config:
            for origin in self.config["allowed_origins"]:
                self.cors_manager.add_allowed_origin(origin)
        
        if "rate_limits" in self.config:
            for rule_config in self.config["rate_limits"]:
                rule = RateLimitRule(**rule_config)
                self.rate_limiter.add_rule(rule)
        
        if "custom_headers" in self.config:
            for name, value in self.config["custom_headers"].items():
                self.headers_manager.add_custom_header(name, value)
    
    def _load_threat_patterns(self) -> List[Dict[str, Any]]:
        """Load threat detection patterns"""
        return [
            {
                "name": "sql_injection",
                "pattern": r"(\bUNION\b|\bSELECT\b|\bINSERT\b|\bUPDATE\b|\bDELETE\b|\bDROP\b)",
                "severity": SecurityLevel.HIGH
            },
            {
                "name": "xss_attempt",
                "pattern": r"<script|javascript:|on\w+\s*=",
                "severity": SecurityLevel.HIGH
            },
            {
                "name": "path_traversal",
                "pattern": r"\.\./|\.\.\\\|%2e%2e%2f|%2e%2e%5c",
                "severity": SecurityLevel.MEDIUM
            },
            {
                "name": "command_injection",
                "pattern": r"[;&|`]|\$\(|\$\{",
                "severity": SecurityLevel.HIGH
            }
        ]
    
    async def process_request(self, request_data: Dict[str, Any], 
                            context: SecurityContext = None) -> Tuple[bool, Dict[str, Any]]:
        """Process incoming request through security middleware"""
        
        # Extract request information
        ip_address = request_data.get("ip_address", "")
        user_agent = request_data.get("user_agent", "")
        origin = request_data.get("origin", "")
        method = request_data.get("method", "GET")
        path = request_data.get("path", "/")
        headers = request_data.get("headers", {})
        body = request_data.get("body", "")
        
        # Security checks
        security_result = {
            "allowed": True,
            "headers": {},
            "rate_limit": {},
            "security_events": []
        }
        
        # 1. Rate limiting
        if context:
            identifier = context.user_id or ip_address
        else:
            identifier = ip_address
        
        # Check API rate limit
        rate_allowed, rate_info = self.rate_limiter.check_rate_limit(
            "api_requests_per_minute", identifier, context
        )
        
        if not rate_allowed:
            security_result["allowed"] = False
            security_result["rate_limit"] = rate_info
            
            # Log security event
            event = SecurityEvent(
                event_type="rate_limit_exceeded",
                severity=SecurityLevel.MEDIUM,
                user_id=context.user_id if context else None,
                ip_address=ip_address,
                timestamp=datetime.now(),
                details={"rule": "api_requests_per_minute", "limit_info": rate_info}
            )
            self.security_events.append(event)
            security_result["security_events"].append(event)
            
            return False, security_result
        
        security_result["rate_limit"] = rate_info
        
        # 2. Threat detection
        threat_detected = self._detect_threats(request_data, context)
        if threat_detected:
            security_result["allowed"] = False
            return False, security_result
        
        # 3. CORS handling
        if origin:
            cors_headers = self.cors_manager.get_cors_headers(origin, method)
            security_result["headers"].update(cors_headers)
        
        # 4. Security headers
        environment = self.config.get("environment", "production")
        security_headers = self.headers_manager.get_headers(environment)
        security_result["headers"].update(security_headers)
        
        # 5. Rate limit headers
        security_result["headers"].update({
            "X-Rate-Limit-Limit": str(rate_info.get("limit", 0)),
            "X-Rate-Limit-Remaining": str(rate_info.get("remaining", 0)),
            "X-Rate-Limit-Reset": str(int(rate_info.get("reset_time", 0)))
        })
        
        return True, security_result
    
    def _detect_threats(self, request_data: Dict[str, Any], 
                       context: SecurityContext = None) -> bool:
        """Detect potential security threats"""
        
        # Check request content for threat patterns
        content_to_check = [
            request_data.get("path", ""),
            request_data.get("query_string", ""),
            str(request_data.get("body", "")),
            request_data.get("user_agent", "")
        ]
        
        for pattern_config in self.threat_patterns:
            pattern = pattern_config["pattern"]
            
            for content in content_to_check:
                if content and re.search(pattern, content, re.IGNORECASE):
                    # Threat detected
                    event = SecurityEvent(
                        event_type="threat_detected",
                        severity=pattern_config["severity"],
                        user_id=context.user_id if context else None,
                        ip_address=request_data.get("ip_address"),
                        timestamp=datetime.now(),
                        details={
                            "threat_type": pattern_config["name"],
                            "pattern": pattern,
                            "content": content[:100],  # First 100 chars
                            "full_request": request_data
                        },
                        action_taken="blocked"
                    )
                    
                    self.security_events.append(event)
                    logger.warning(f"Threat detected: {pattern_config['name']} from {request_data.get('ip_address')}")
                    
                    return True
        
        return False
    
    def get_security_events(self, limit: int = 100) -> List[SecurityEvent]:
        """Get recent security events"""
        return self.security_events[-limit:]

# Global instances
_rate_limiter: Optional[RateLimiter] = None
_security_middleware: Optional[SecurityMiddleware] = None

def get_rate_limiter() -> RateLimiter:
    """Get global rate limiter instance"""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter

def get_security_middleware(config: Dict[str, Any] = None) -> SecurityMiddleware:
    """Get global security middleware instance"""
    global _security_middleware
    if _security_middleware is None:
        _security_middleware = SecurityMiddleware(config)
    return _security_middleware

def rate_limit(rule_name: str):
    """Decorator for rate limiting"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Extract context and identifier
            context = None
            for arg in args:
                if isinstance(arg, SecurityContext):
                    context = arg
                    break
            
            identifier = context.ip_address if context else "unknown"
            
            rate_limiter = get_rate_limiter()
            allowed, info = rate_limiter.check_rate_limit(rule_name, identifier, context)
            
            if not allowed:
                raise Exception(f"Rate limit exceeded: {info}")
            
            return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
        
        return wrapper
    return decorator