"""
Security Auditing and Monitoring Module

Provides comprehensive security monitoring:
- Real-time security event tracking
- Audit logging for compliance
- Threat detection and alerting
- User activity monitoring
- System security metrics
"""

import json
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set
from enum import Enum
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import threading
import queue
import os

logger = logging.getLogger(__name__)

class SecurityEventType(Enum):
    """Types of security events to monitor"""
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILURE = "login_failure"
    LOGIN_BRUTE_FORCE = "login_brute_force"
    PASSWORD_RESET = "password_reset"
    PASSWORD_CHANGE = "password_change"
    ACCOUNT_LOCKED = "account_locked"
    ACCOUNT_UNLOCKED = "account_unlocked"
    REGISTRATION = "registration"
    PERMISSION_DENIED = "permission_denied"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    DATA_ACCESS = "data_access"
    DATA_MODIFICATION = "data_modification"
    API_ABUSE = "api_abuse"
    SECURITY_VIOLATION = "security_violation"
    SYSTEM_ERROR = "system_error"
    ADMIN_ACTION = "admin_action"

class ThreatLevel(Enum):
    """Threat severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertChannel(Enum):
    """Alert notification channels"""
    LOG = "log"
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    DASHBOARD = "dashboard"

@dataclass
class SecurityEvent:
    """Security event data structure"""
    event_type: SecurityEventType
    timestamp: datetime
    user_id: Optional[str] = None
    username: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    resource: Optional[str] = None
    action: Optional[str] = None
    result: Optional[str] = None
    threat_level: ThreatLevel = ThreatLevel.LOW
    details: Dict[str, Any] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    
    def __post_init__(self):
        if self.details is None:
            self.details = {}
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)

@dataclass
class ThreatPattern:
    """Pattern for threat detection"""
    name: str
    event_types: List[SecurityEventType]
    threshold: int
    time_window_minutes: int
    threat_level: ThreatLevel
    description: str
    conditions: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.conditions is None:
            self.conditions = {}

class SecurityMetrics:
    """Real-time security metrics tracking"""
    
    def __init__(self):
        self.metrics = defaultdict(int)
        self.time_series = defaultdict(lambda: deque(maxlen=1440))  # 24 hours of minutes
        self.lock = threading.Lock()
    
    def increment(self, metric_name: str, value: int = 1):
        """Increment a security metric"""
        with self.lock:
            self.metrics[metric_name] += value
            self.time_series[metric_name].append({
                'timestamp': datetime.utcnow(),
                'value': value
            })
    
    def get_metric(self, metric_name: str) -> int:
        """Get current metric value"""
        return self.metrics.get(metric_name, 0)
    
    def get_time_series(self, metric_name: str, hours: int = 1) -> List[Dict[str, Any]]:
        """Get time series data for a metric"""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        with self.lock:
            return [
                entry for entry in self.time_series[metric_name]
                if entry['timestamp'] > cutoff
            ]
    
    def get_all_metrics(self) -> Dict[str, int]:
        """Get all current metrics"""
        return dict(self.metrics)

class ThreatDetector:
    """Detects security threats based on patterns"""
    
    def __init__(self):
        self.patterns = self._load_threat_patterns()
        self.event_buffer = defaultdict(lambda: deque(maxlen=1000))
        self.lock = threading.Lock()
    
    def _load_threat_patterns(self) -> List[ThreatPattern]:
        """Load predefined threat detection patterns"""
        return [
            ThreatPattern(
                name="Brute Force Login",
                event_types=[SecurityEventType.LOGIN_FAILURE],
                threshold=5,
                time_window_minutes=15,
                threat_level=ThreatLevel.HIGH,
                description="Multiple failed login attempts from same IP",
                conditions={'same_ip': True}
            ),
            ThreatPattern(
                name="Rate Limit Abuse",
                event_types=[SecurityEventType.RATE_LIMIT_EXCEEDED],
                threshold=3,
                time_window_minutes=5,
                threat_level=ThreatLevel.HIGH,
                description="Persistent rate limit violations",
                conditions={'same_ip': True}
            ),
            ThreatPattern(
                name="Privilege Escalation",
                event_types=[SecurityEventType.PERMISSION_DENIED],
                threshold=5,
                time_window_minutes=10,
                threat_level=ThreatLevel.CRITICAL,
                description="Multiple attempts to access unauthorized resources",
                conditions={'same_user': True}
            )
        ]
    
    def add_event(self, event: SecurityEvent):
        """Add event to threat detection buffer"""
        with self.lock:
            for pattern in self.patterns:
                if event.event_type in pattern.event_types:
                    self.event_buffer[pattern.name].append(event)
    
    def detect_threats(self) -> List[Dict[str, Any]]:
        """Detect threats based on current event patterns"""
        threats = []
        cutoff_time = datetime.utcnow() - timedelta(hours=1)
        
        with self.lock:
            for pattern in self.patterns:
                recent_events = [
                    event for event in self.event_buffer[pattern.name]
                    if event.timestamp > cutoff_time
                ]
                
                if len(recent_events) >= pattern.threshold:
                    threat = self._analyze_pattern_match(pattern, recent_events)
                    if threat:
                        threats.append(threat)
        
        return threats
    
    def _analyze_pattern_match(self, pattern: ThreatPattern, events: List[SecurityEvent]) -> Optional[Dict[str, Any]]:
        """Analyze if events match threat pattern conditions"""
        window_start = datetime.utcnow() - timedelta(minutes=pattern.time_window_minutes)
        window_events = [e for e in events if e.timestamp > window_start]
        
        if len(window_events) < pattern.threshold:
            return None
        
        # Check pattern-specific conditions
        if pattern.conditions.get('same_ip'):
            ips = {e.ip_address for e in window_events if e.ip_address}
            if len(ips) > 1:
                return None
        
        if pattern.conditions.get('same_user'):
            users = {e.user_id for e in window_events if e.user_id}
            if len(users) > 1:
                return None
        
        # Create threat alert
        return {
            'pattern_name': pattern.name,
            'description': pattern.description,
            'threat_level': pattern.threat_level.value,
            'event_count': len(window_events),
            'time_window': pattern.time_window_minutes,
            'first_event': window_events[0].timestamp.isoformat(),
            'last_event': window_events[-1].timestamp.isoformat(),
            'affected_ips': list({e.ip_address for e in window_events if e.ip_address}),
            'affected_users': list({e.username for e in window_events if e.username})
        }

class AuditLogger:
    """Handles audit logging for compliance"""
    
    def __init__(self, log_directory: str = "logs/audit"):
        self.log_directory = log_directory
        self.ensure_log_directory()
        self.audit_logger = self._setup_audit_logger()
    
    def ensure_log_directory(self):
        """Ensure audit log directory exists"""
        os.makedirs(self.log_directory, exist_ok=True)
    
    def _setup_audit_logger(self) -> logging.Logger:
        """Setup dedicated audit logger"""
        audit_logger = logging.getLogger('security_audit')
        audit_logger.setLevel(logging.INFO)
        
        # Create file handler
        log_file = os.path.join(self.log_directory, 'security_audit.log')
        handler = logging.FileHandler(log_file, encoding='utf-8')
        
        # Custom formatter for audit logs
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S UTC'
        )
        handler.setFormatter(formatter)
        audit_logger.addHandler(handler)
        
        return audit_logger
    
    def log_event(self, event: SecurityEvent):
        """Log security event for audit trail"""
        try:
            # Convert event to audit record
            audit_record = {
                'timestamp': event.timestamp.isoformat(),
                'event_type': event.event_type.value,
                'user_id': event.user_id,
                'username': event.username,
                'ip_address': event.ip_address,
                'resource': event.resource,
                'action': event.action,
                'result': event.result,
                'threat_level': event.threat_level.value,
                'details': event.details
            }
            
            # Log as JSON for easy parsing
            self.audit_logger.info(json.dumps(audit_record, default=str))
            
        except Exception as e:
            logger.error(f"Failed to log audit event: {e}")

class SecurityMonitor:
    """Main security monitoring service"""
    
    def __init__(self):
        self.metrics = SecurityMetrics()
        self.threat_detector = ThreatDetector()
        self.audit_logger = AuditLogger()
        self.event_queue = queue.Queue()
        self.running = False
        self.monitor_thread = None
        
        # Start monitoring
        self.start_monitoring()
    
    def start_monitoring(self):
        """Start security monitoring"""
        if not self.running:
            self.running = True
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
            logger.info("Security monitoring started")
    
    def stop_monitoring(self):
        """Stop security monitoring"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Security monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                # Process events
                while not self.event_queue.empty():
                    event = self.event_queue.get_nowait()
                    self._process_event(event)
                
                # Check for threats
                threats = self.threat_detector.detect_threats()
                for threat in threats:
                    self._handle_threat(threat)
                
                # Brief pause
                threading.Event().wait(1)
                
            except Exception as e:
                logger.error(f"Security monitoring error: {e}")
    
    def log_event(self, event_type: SecurityEventType, **kwargs):
        """Log a security event"""
        event = SecurityEvent(
            event_type=event_type,
            timestamp=datetime.utcnow(),
            **kwargs
        )
        
        # Queue for processing
        self.event_queue.put(event)
    
    def _process_event(self, event: SecurityEvent):
        """Process a security event"""
        try:
            # Update metrics
            self.metrics.increment(f"events.{event.event_type.value}")
            self.metrics.increment("events.total")
            
            # Add to threat detection
            self.threat_detector.add_event(event)
            
            # Log for audit
            self.audit_logger.log_event(event)
            
        except Exception as e:
            logger.error(f"Failed to process security event: {e}")
    
    def _handle_threat(self, threat: Dict[str, Any]):
        """Handle detected threat"""
        try:
            threat_level = ThreatLevel(threat['threat_level'])
            
            # Log threat
            logger.warning(f"Security threat detected: {threat['pattern_name']} - {threat['description']}")
            
            # Send alerts based on threat level
            if threat_level == ThreatLevel.CRITICAL:
                logger.critical(f"CRITICAL security threat: {threat['pattern_name']}")
            elif threat_level == ThreatLevel.HIGH:
                logger.error(f"HIGH security threat: {threat['pattern_name']}")
            
        except Exception as e:
            logger.error(f"Failed to handle threat: {e}")
    
    def get_security_metrics(self) -> Dict[str, Any]:
        """Get current security metrics"""
        return {
            'current_metrics': self.metrics.get_all_metrics(),
            'recent_threats': len(self.threat_detector.detect_threats()),
            'monitoring_status': 'active' if self.running else 'inactive',
            'queue_size': self.event_queue.qsize()
        }

# Global security monitor instance
security_monitor = SecurityMonitor()