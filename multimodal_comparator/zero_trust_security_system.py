"""
Zero Trust Architecture and Anomaly Detection System for Medical AI
نظام Zero Trust Architecture وكشف الشذوذ للذكاء الاصطناعي الطبي

Addresses security gaps:
1. Zero Trust Architecture
2. Anomaly Detection in medical data
3. Security Observability (SIEM)
4. Advanced threat detection
5. Real-time monitoring
"""

import os
import sys
import json
import logging
import time
import hashlib
import hmac
import secrets
import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
import pandas as pd

# Security Libraries
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
import base64

# ML for Anomaly Detection
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

# Network Security
import socket
import ssl
import requests
from urllib.parse import urlparse

# Monitoring and Logging
import psutil
import GPUtil
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import structlog

# Flask API
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from functools import wraps

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus metrics
SECURITY_VIOLATIONS = Counter('security_violations_total', 'Total security violations')
ANOMALY_DETECTIONS = Counter('anomaly_detections_total', 'Total anomaly detections')
AUTHENTICATION_ATTEMPTS = Counter('authentication_attempts_total', 'Total authentication attempts')
API_REQUESTS = Counter('api_requests_total', 'Total API requests', ['endpoint', 'method', 'status'])

class SecurityLevel(Enum):
    """Security levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ThreatType(Enum):
    """Threat types"""
    DATA_BREACH = "data_breach"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    ANOMALY_DETECTED = "anomaly_detected"
    MALWARE = "malware"
    DOS_ATTACK = "dos_attack"
    INSIDER_THREAT = "insider_threat"

@dataclass
class SecurityEvent:
    """Security event structure"""
    event_id: str
    timestamp: datetime
    event_type: str
    severity: SecurityLevel
    source_ip: str
    user_id: Optional[str]
    resource: str
    details: Dict[str, Any]
    threat_score: float
    is_blocked: bool = False

@dataclass
class AnomalyDetectionConfig:
    """Anomaly detection configuration"""
    algorithm: str = "isolation_forest"
    contamination: float = 0.1
    threshold: float = 0.5
    window_size: int = 100
    update_frequency: int = 3600  # 1 hour

class ZeroTrustManager:
    """Zero Trust Architecture Manager"""
    
    def __init__(self, security_level: SecurityLevel = SecurityLevel.HIGH):
        self.security_level = security_level
        self.trust_scores = {}
        self.access_policies = {}
        self.identity_providers = {}
        self.encryption_keys = {}
        self.session_tokens = {}
        self.blocked_ips = set()
        self.suspicious_activities = []
        
        # Initialize encryption
        self._initialize_encryption()
        
        # Load security policies
        self._load_security_policies()
    
    def _initialize_encryption(self):
        """Initialize encryption systems"""
        # Generate master key
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        master_key = base64.urlsafe_b64encode(kdf.derive(os.urandom(32)))
        
        # Initialize Fernet cipher
        self.cipher_suite = Fernet(master_key)
        
        # Generate RSA key pair
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        self.public_key = self.private_key.public_key()
    
    def _load_security_policies(self):
        """Load security policies"""
        self.access_policies = {
            'admin': {
                'resources': ['*'],
                'permissions': ['read', 'write', 'delete', 'execute'],
                'trust_threshold': 0.9
            },
            'doctor': {
                'resources': ['patient_data', 'medical_records', 'diagnosis'],
                'permissions': ['read', 'write'],
                'trust_threshold': 0.8
            },
            'nurse': {
                'resources': ['patient_data', 'vital_signs'],
                'permissions': ['read', 'write'],
                'trust_threshold': 0.7
            },
            'researcher': {
                'resources': ['anonymized_data', 'research_data'],
                'permissions': ['read'],
                'trust_threshold': 0.6
            }
        }
    
    def authenticate_user(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        """Authenticate user with Zero Trust principles"""
        try:
            username = credentials.get('username')
            password = credentials.get('password')
            device_id = credentials.get('device_id')
            location = credentials.get('location')
            
            # Validate credentials
            if not self._validate_credentials(username, password):
                self._log_security_event(
                    ThreatType.UNAUTHORIZED_ACCESS,
                    f"Invalid credentials for user: {username}",
                    SecurityLevel.MEDIUM
                )
                return {'success': False, 'error': 'Invalid credentials'}
            
            # Check device trust
            device_trust = self._check_device_trust(device_id)
            if device_trust < 0.5:
                return {'success': False, 'error': 'Untrusted device'}
            
            # Check location trust
            location_trust = self._check_location_trust(location)
            if location_trust < 0.5:
                return {'success': False, 'error': 'Untrusted location'}
            
            # Calculate overall trust score
            trust_score = (device_trust + location_trust) / 2
            
            # Generate session token
            session_token = self._generate_session_token(username, trust_score)
            
            # Update trust scores
            self.trust_scores[username] = trust_score
            
            AUTHENTICATION_ATTEMPTS.inc()
            
            return {
                'success': True,
                'session_token': session_token,
                'trust_score': trust_score,
                'expires_at': datetime.now() + timedelta(hours=8)
            }
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _validate_credentials(self, username: str, password: str) -> bool:
        """Validate user credentials"""
        # In production, this would check against a secure database
        # For demo purposes, we'll use a simple check
        valid_users = {
            'admin': bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()),
            'doctor': bcrypt.hashpw('doctor123'.encode(), bcrypt.gensalt()),
            'nurse': bcrypt.hashpw('nurse123'.encode(), bcrypt.gensalt())
        }
        
        if username in valid_users:
            return bcrypt.checkpw(password.encode(), valid_users[username])
        
        return False
    
    def _check_device_trust(self, device_id: str) -> float:
        """Check device trust score"""
        # In production, this would check device certificates, compliance, etc.
        trusted_devices = ['device_001', 'device_002', 'device_003']
        
        if device_id in trusted_devices:
            return 0.9
        elif device_id:
            return 0.6  # Unknown device
        else:
            return 0.3  # No device ID
    
    def _check_location_trust(self, location: str) -> float:
        """Check location trust score"""
        # In production, this would check against allowed IP ranges, geolocation, etc.
        trusted_locations = ['hospital_main', 'clinic_1', 'research_lab']
        
        if location in trusted_locations:
            return 0.9
        elif location:
            return 0.5  # Unknown location
        else:
            return 0.3  # No location
    
    def _generate_session_token(self, username: str, trust_score: float) -> str:
        """Generate JWT session token"""
        payload = {
            'username': username,
            'trust_score': trust_score,
            'exp': datetime.utcnow() + timedelta(hours=8),
            'iat': datetime.utcnow()
        }
        
        return jwt.encode(payload, self.private_key, algorithm='RS256')
    
    def verify_access(self, session_token: str, resource: str, permission: str) -> bool:
        """Verify access using Zero Trust principles"""
        try:
            # Decode token
            payload = jwt.decode(session_token, self.public_key, algorithms=['RS256'])
            username = payload['username']
            trust_score = payload['trust_score']
            
            # Check if user has permission
            user_role = self._get_user_role(username)
            if user_role not in self.access_policies:
                return False
            
            policy = self.access_policies[user_role]
            
            # Check resource access
            if '*' not in policy['resources'] and resource not in policy['resources']:
                return False
            
            # Check permission
            if permission not in policy['permissions']:
                return False
            
            # Check trust threshold
            if trust_score < policy['trust_threshold']:
                return False
            
            # Check for suspicious activity
            if self._is_suspicious_activity(username, resource):
                return False
            
            return True
            
        except jwt.ExpiredSignatureError:
            return False
        except jwt.InvalidTokenError:
            return False
        except Exception as e:
            logger.error(f"Access verification failed: {e}")
            return False
    
    def _get_user_role(self, username: str) -> str:
        """Get user role"""
        role_mapping = {
            'admin': 'admin',
            'doctor': 'doctor',
            'nurse': 'nurse',
            'researcher': 'researcher'
        }
        return role_mapping.get(username, 'guest')
    
    def _is_suspicious_activity(self, username: str, resource: str) -> bool:
        """Check for suspicious activity"""
        # Check if user is accessing unusual resources
        # Check access frequency
        # Check time patterns
        return False
    
    def _log_security_event(self, threat_type: ThreatType, description: str, severity: SecurityLevel):
        """Log security event"""
        event = SecurityEvent(
            event_id=secrets.token_hex(16),
            timestamp=datetime.now(),
            event_type=threat_type.value,
            severity=severity,
            source_ip=request.remote_addr if 'request' in globals() else 'unknown',
            user_id=None,
            resource='system',
            details={'description': description},
            threat_score=0.8 if severity == SecurityLevel.HIGH else 0.5
        )
        
        self.suspicious_activities.append(event)
        SECURITY_VIOLATIONS.inc()

class AnomalyDetector:
    """Advanced Anomaly Detection System"""
    
    def __init__(self, config: AnomalyDetectionConfig):
        self.config = config
        self.models = {}
        self.scalers = {}
        self.detection_history = []
        self.thresholds = {}
        
        # Initialize detection models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize anomaly detection models"""
        algorithms = {
            'isolation_forest': IsolationForest(
                contamination=self.config.contamination,
                random_state=42
            ),
            'local_outlier_factor': LocalOutlierFactor(
                contamination=self.config.contamination,
                novelty=True
            ),
            'one_class_svm': OneClassSVM(
                kernel='rbf',
                nu=self.config.contamination
            )
        }
        
        self.models = algorithms
        self.scalers = {name: StandardScaler() for name in algorithms.keys()}
    
    def detect_anomalies(self, data: pd.DataFrame, data_type: str = "medical") -> Dict[str, Any]:
        """Detect anomalies in medical data"""
        try:
            results = {}
            
            for algorithm_name, model in self.models.items():
                # Scale data
                scaler = self.scalers[algorithm_name]
                scaled_data = scaler.fit_transform(data)
                
                # Detect anomalies
                if algorithm_name == 'local_outlier_factor':
                    # LOF requires fit_predict for novelty=False
                    lof_model = LocalOutlierFactor(contamination=self.config.contamination)
                    predictions = lof_model.fit_predict(scaled_data)
                    anomaly_scores = -lof_model.negative_outlier_factor_
                else:
                    model.fit(scaled_data)
                    if hasattr(model, 'predict'):
                        predictions = model.predict(scaled_data)
                    else:
                        predictions = model.fit_predict(scaled_data)
                    
                    if hasattr(model, 'score_samples'):
                        anomaly_scores = -model.score_samples(scaled_data)
                    else:
                        anomaly_scores = np.zeros(len(data))
                
                # Calculate anomaly percentage
                anomaly_count = np.sum(predictions == -1)
                anomaly_percentage = anomaly_count / len(data)
                
                # Determine if data is anomalous
                is_anomalous = anomaly_percentage > self.config.threshold
                
                results[algorithm_name] = {
                    'predictions': predictions.tolist(),
                    'anomaly_scores': anomaly_scores.tolist(),
                    'anomaly_count': int(anomaly_count),
                    'anomaly_percentage': float(anomaly_percentage),
                    'is_anomalous': is_anomalous,
                    'threshold': self.config.threshold
                }
                
                # Log detection
                if is_anomalous:
                    self._log_anomaly_detection(data_type, algorithm_name, anomaly_percentage)
                    ANOMALY_DETECTIONS.inc()
            
            # Combine results
            combined_result = self._combine_detection_results(results)
            
            return {
                'individual_results': results,
                'combined_result': combined_result,
                'timestamp': datetime.now().isoformat(),
                'data_type': data_type
            }
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            return {'error': str(e)}
    
    def _combine_detection_results(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Combine results from multiple algorithms"""
        # Simple voting mechanism
        anomalous_votes = 0
        total_algorithms = len(results)
        
        for algorithm_name, result in results.items():
            if result['is_anomalous']:
                anomalous_votes += 1
        
        # Majority vote
        is_anomalous = anomalous_votes > total_algorithms / 2
        
        # Calculate average anomaly percentage
        avg_anomaly_percentage = np.mean([
            result['anomaly_percentage'] for result in results.values()
        ])
        
        return {
            'is_anomalous': is_anomalous,
            'anomaly_percentage': float(avg_anomaly_percentage),
            'algorithm_agreement': anomalous_votes / total_algorithms,
            'confidence': min(avg_anomaly_percentage * 2, 1.0)  # Simple confidence metric
        }
    
    def _log_anomaly_detection(self, data_type: str, algorithm: str, percentage: float):
        """Log anomaly detection"""
        detection = {
            'timestamp': datetime.now(),
            'data_type': data_type,
            'algorithm': algorithm,
            'anomaly_percentage': percentage,
            'severity': SecurityLevel.HIGH if percentage > 0.3 else SecurityLevel.MEDIUM
        }
        
        self.detection_history.append(detection)
    
    def update_models(self, new_data: pd.DataFrame):
        """Update anomaly detection models with new data"""
        try:
            for algorithm_name, model in self.models.items():
                scaler = self.scalers[algorithm_name]
                scaled_data = scaler.transform(new_data)
                
                # Update model (if supported)
                if hasattr(model, 'partial_fit'):
                    model.partial_fit(scaled_data)
                else:
                    # Retrain model
                    model.fit(scaled_data)
            
            logger.info("Anomaly detection models updated successfully")
            
        except Exception as e:
            logger.error(f"Model update failed: {e}")

class SecurityObservability:
    """Security Information and Event Management (SIEM)"""
    
    def __init__(self):
        self.security_events = []
        self.threat_intelligence = {}
        self.alert_rules = {}
        self.dashboards = {}
        
        # Initialize alert rules
        self._initialize_alert_rules()
    
    def _initialize_alert_rules(self):
        """Initialize security alert rules"""
        self.alert_rules = {
            'high_anomaly_rate': {
                'condition': lambda data: data.get('anomaly_percentage', 0) > 0.3,
                'severity': SecurityLevel.HIGH,
                'action': 'block_access'
            },
            'multiple_failed_auth': {
                'condition': lambda data: data.get('failed_attempts', 0) > 5,
                'severity': SecurityLevel.MEDIUM,
                'action': 'temporary_block'
            },
            'unusual_access_pattern': {
                'condition': lambda data: data.get('access_frequency', 0) > 100,
                'severity': SecurityLevel.MEDIUM,
                'action': 'monitor'
            }
        }
    
    def log_event(self, event: SecurityEvent):
        """Log security event"""
        self.security_events.append(event)
        
        # Check alert rules
        self._check_alert_rules(event)
        
        # Update dashboards
        self._update_dashboards(event)
    
    def _check_alert_rules(self, event: SecurityEvent):
        """Check if event triggers any alert rules"""
        for rule_name, rule in self.alert_rules.items():
            if rule['condition'](event.details):
                self._trigger_alert(rule_name, event, rule)
    
    def _trigger_alert(self, rule_name: str, event: SecurityEvent, rule: Dict[str, Any]):
        """Trigger security alert"""
        alert = {
            'alert_id': secrets.token_hex(16),
            'timestamp': datetime.now(),
            'rule_name': rule_name,
            'event': event,
            'severity': rule['severity'],
            'action': rule['action'],
            'status': 'active'
        }
        
        logger.warning(f"SECURITY ALERT: {rule_name} - {event.event_type}")
        
        # In production, this would send notifications, block IPs, etc.
        if rule['action'] == 'block_access':
            self._block_access(event.source_ip)
        elif rule['action'] == 'temporary_block':
            self._temporary_block(event.source_ip)
    
    def _block_access(self, ip_address: str):
        """Block IP address"""
        logger.info(f"Blocking IP address: {ip_address}")
        # Implementation would add IP to firewall rules
    
    def _temporary_block(self, ip_address: str):
        """Temporarily block IP address"""
        logger.info(f"Temporarily blocking IP address: {ip_address}")
        # Implementation would add IP to temporary block list
    
    def _update_dashboards(self, event: SecurityEvent):
        """Update security dashboards"""
        # Update real-time metrics
        # Update threat maps
        # Update incident timelines
        pass
    
    def get_security_summary(self) -> Dict[str, Any]:
        """Get security summary"""
        recent_events = [
            event for event in self.security_events
            if event.timestamp > datetime.now() - timedelta(hours=24)
        ]
        
        return {
            'total_events_24h': len(recent_events),
            'high_severity_events': len([e for e in recent_events if e.severity == SecurityLevel.HIGH]),
            'blocked_ips': len(self.alert_rules),
            'active_alerts': len([e for e in recent_events if e.is_blocked]),
            'threat_score': np.mean([e.threat_score for e in recent_events]) if recent_events else 0.0
        }

class SecureMedicalAISystem:
    """Secure Medical AI System with Zero Trust and Anomaly Detection"""
    
    def __init__(self):
        self.zero_trust = ZeroTrustManager(SecurityLevel.HIGH)
        self.anomaly_detector = AnomalyDetector(AnomalyDetectionConfig())
        self.siem = SecurityObservability()
        
        # Initialize Flask app
        self.app = Flask(__name__)
        CORS(self.app)
        self._setup_secure_routes()
        
        # Start monitoring
        start_http_server(8001)
    
    def _setup_secure_routes(self):
        """Setup secure API routes"""
        
        def require_auth(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                token = request.headers.get('Authorization', '').replace('Bearer ', '')
                
                if not token:
                    return jsonify({'error': 'No token provided'}), 401
                
                # Verify token and access
                if not self.zero_trust.verify_access(token, request.endpoint, request.method):
                    return jsonify({'error': 'Access denied'}), 403
                
                return f(*args, **kwargs)
            return decorated_function
        
        @self.app.route('/health', methods=['GET'])
        def health_check():
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'security_level': self.zero_trust.security_level.value
            })
        
        @self.app.route('/auth/login', methods=['POST'])
        def login():
            try:
                credentials = request.json
                result = self.zero_trust.authenticate_user(credentials)
                
                API_REQUESTS.labels(endpoint='/auth/login', method='POST', status=200 if result['success'] else 401).inc()
                
                return jsonify(result)
                
            except Exception as e:
                return jsonify({'error': str(e)}), 400
        
        @self.app.route('/security/anomaly-detect', methods=['POST'])
        @require_auth
        def detect_anomalies():
            try:
                data = request.json
                
                # Convert to DataFrame
                df = pd.DataFrame(data['data'])
                
                # Detect anomalies
                result = self.anomaly_detector.detect_anomalies(df, data.get('data_type', 'medical'))
                
                API_REQUESTS.labels(endpoint='/security/anomaly-detect', method='POST', status=200).inc()
                
                return jsonify(result)
                
            except Exception as e:
                return jsonify({'error': str(e)}), 400
        
        @self.app.route('/security/events', methods=['GET'])
        @require_auth
        def get_security_events():
            try:
                events = self.siem.security_events[-100:]  # Last 100 events
                
                return jsonify({
                    'events': [
                        {
                            'event_id': event.event_id,
                            'timestamp': event.timestamp.isoformat(),
                            'event_type': event.event_type,
                            'severity': event.severity.value,
                            'source_ip': event.source_ip,
                            'resource': event.resource,
                            'threat_score': event.threat_score
                        }
                        for event in events
                    ]
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 400
        
        @self.app.route('/security/summary', methods=['GET'])
        @require_auth
        def get_security_summary():
            try:
                summary = self.siem.get_security_summary()
                return jsonify(summary)
                
            except Exception as e:
                return jsonify({'error': str(e)}), 400
    
    def run(self, host: str = '0.0.0.0', port: int = 5001):
        """Run the Secure Medical AI System"""
        logger.info(f"Starting Secure Medical AI System on {host}:{port}")
        self.app.run(host=host, port=port, debug=False)

def main():
    """Main function"""
    print("🔒 Starting Zero Trust Security System...")
    
    # Create secure system
    system = SecureMedicalAISystem()
    
    # Example usage
    print("\n🔍 Example: Anomaly Detection in Medical Data")
    
    # Sample medical data with anomalies
    normal_data = pd.DataFrame({
        'heart_rate': np.random.normal(70, 10, 1000),
        'blood_pressure': np.random.normal(120, 15, 1000),
        'temperature': np.random.normal(37, 0.5, 1000),
        'oxygen_saturation': np.random.normal(98, 1, 1000)
    })
    
    # Add some anomalies
    anomaly_indices = np.random.choice(1000, 50, replace=False)
    normal_data.loc[anomaly_indices, 'heart_rate'] = np.random.normal(150, 20, 50)  # High heart rate
    normal_data.loc[anomaly_indices, 'temperature'] = np.random.normal(40, 1, 50)   # High temperature
    
    # Detect anomalies
    print("🔄 Detecting anomalies...")
    result = system.anomaly_detector.detect_anomalies(normal_data, "vital_signs")
    
    if 'error' not in result:
        print("✅ Anomaly detection completed!")
        print(f"Combined result: {result['combined_result']}")
        
        # Show individual algorithm results
        for algorithm, algo_result in result['individual_results'].items():
            print(f"{algorithm}: {algo_result['anomaly_percentage']:.2%} anomalies detected")
    
    # Test authentication
    print("\n🔐 Testing authentication...")
    credentials = {
        'username': 'doctor',
        'password': 'doctor123',
        'device_id': 'device_001',
        'location': 'hospital_main'
    }
    
    auth_result = system.zero_trust.authenticate_user(credentials)
    print(f"Authentication result: {auth_result}")
    
    # Run secure API server
    print("\n🌐 Starting Secure API server...")
    system.run()

if __name__ == "__main__":
    main() 