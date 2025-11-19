"""
Audit logging system for tracking user actions and system events
"""
from datetime import datetime
from typing import Optional, Dict, Any
import json
import os
from .database import SessionLocal
from .models import User, AuditLog as AuditLogModel
from .logging_config import logger


class AuditLog:
    """Audit logging system for medical AI system"""
    
    def __init__(self):
        """Initialize audit logging system"""
        self.audit_log_file = "logs/audit.log"
        self._ensure_log_directory()
    
    def _ensure_log_directory(self):
        """Ensure logs directory exists"""
        log_dir = os.path.dirname(self.audit_log_file)
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    def log_user_action(
        self,
        user_id: int,
        action: str,
        resource_type: str,
        resource_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        success: bool = True,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """
        Log a user action for audit trail
        
        Args:
            user_id: ID of the user performing the action
            action: Type of action (create, read, update, delete, etc.)
            resource_type: Type of resource being accessed
            resource_id: ID of the specific resource (if applicable)
            details: Additional details about the action
            success: Whether the action was successful
            ip_address: IP address of the request
            user_agent: User agent of the request
        """
        # Create database entry
        db = None
        try:
            db = SessionLocal()
            audit_entry = AuditLogModel(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=json.dumps(details) if details else None,
                success=success,
                ip_address=ip_address,
                user_agent=user_agent
            )
            db.add(audit_entry)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to write to audit log database: {e}")
        finally:
            if db:
                db.close()
        
        # Also log to file for backup
        file_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "details": details,
            "success": success,
            "ip_address": ip_address,
            "user_agent": user_agent
        }
        
        # Log to file
        self._log_to_file(file_entry)
        
        # Log to console
        log_msg = (
            f"Audit: User {user_id} {action} {resource_type} "
            f"{'successful' if success else 'failed'}"
        )
        if resource_id:
            log_msg += f" (ID: {resource_id})"
        logger.info(log_msg)
    
    def log_system_event(
        self,
        event_type: str,
        description: str,
        severity: str = "info",
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Log a system event
        
        Args:
            event_type: Type of system event
            description: Description of the event
            severity: Severity level (info, warning, error, critical)
            details: Additional details about the event
        """
        system_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "description": description,
            "severity": severity,
            "details": details
        }
        
        # Log to file
        self._log_to_file(system_entry)
        
        # Log to console
        log_msg = f"System Event: {event_type} - {description}"
        if severity == "error":
            logger.error(log_msg)
        elif severity == "warning":
            logger.warning(log_msg)
        else:
            logger.info(log_msg)
    
    def log_model_training(
        self,
        model_name: str,
        version: str,
        training_data_size: int,
        accuracy: float,
        duration: float
    ):
        """
        Log model training events
        
        Args:
            model_name: Name of the model
            version: Version of the model
            training_data_size: Size of training dataset
            accuracy: Model accuracy
            duration: Training duration in seconds
        """
        training_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "model_training",
            "model_name": model_name,
            "version": version,
            "training_data_size": training_data_size,
            "accuracy": accuracy,
            "duration": duration
        }
        
        # Log to file
        self._log_to_file(training_entry)
        
        # Log to console
        log_msg = (
            f"Model Training: {model_name} v{version} "
            f"Accuracy: {accuracy:.4f} "
            f"Duration: {duration:.2f}s"
        )
        logger.info(log_msg)
    
    def _log_to_file(self, entry: Dict[str, Any]):
        """
        Log entry to audit log file
        
        Args:
            entry: Dictionary containing audit log entry
        """
        try:
            with open(self.audit_log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            logger.error(f"Failed to write to audit log: {e}")
    
    def get_user_audit_logs(
        self, 
        user_id: int, 
        limit: int = 100
    ) -> list:
        """
        Get audit logs for a specific user
        
        Args:
            user_id: ID of the user
            limit: Maximum number of logs to return
            
        Returns:
            List of audit log entries
        """
        db = None
        try:
            db = SessionLocal()
            logs = db.query(AuditLogModel).filter(
                AuditLogModel.user_id == user_id
            ).order_by(
                AuditLogModel.timestamp.desc()
            ).limit(limit).all()
            
            return [
                {
                    "id": log.id,
                    "timestamp": (
                        log.timestamp.isoformat() if log.timestamp else None
                    ),
                    "user_id": log.user_id,
                    "action": log.action,
                    "resource_type": log.resource_type,
                    "resource_id": log.resource_id,
                    "details": (
                        json.loads(log.details) if log.details else None
                    ),
                    "success": log.success,
                    "ip_address": log.ip_address,
                    "user_agent": log.user_agent
                }
                for log in logs
            ]
        except Exception as e:
            logger.error(f"Failed to fetch user audit logs: {e}")
            return []
        finally:
            if db:
                db.close()
    
    def get_audit_logs_by_action(
        self, 
        action: str, 
        limit: int = 100
    ) -> list:
        """
        Get audit logs for a specific action type
        
        Args:
            action: Action type to filter by
            limit: Maximum number of logs to return
            
        Returns:
            List of audit log entries
        """
        db = None
        try:
            db = SessionLocal()
            logs = db.query(AuditLogModel).filter(
                AuditLogModel.action == action
            ).order_by(
                AuditLogModel.timestamp.desc()
            ).limit(limit).all()
            
            return [
                {
                    "id": log.id,
                    "timestamp": (
                        log.timestamp.isoformat() if log.timestamp else None
                    ),
                    "user_id": log.user_id,
                    "action": log.action,
                    "resource_type": log.resource_type,
                    "resource_id": log.resource_id,
                    "details": (
                        json.loads(log.details) if log.details else None
                    ),
                    "success": log.success,
                    "ip_address": log.ip_address,
                    "user_agent": log.user_agent
                }
                for log in logs
            ]
        except Exception as e:
            logger.error(f"Failed to fetch audit logs by action: {e}")
            return []
        finally:
            if db:
                db.close()


# Global audit logger instance
audit_logger = AuditLog()


def get_user_info(user_id: int) -> Optional[Dict[str, Any]]:
    """
    Get user information for audit logging
    
    Args:
        user_id: ID of the user
        
    Returns:
        Dictionary with user information or None if not found
    """
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            return {
                "id": user.id,
                "email": user.email,
                "is_active": user.is_active,
                "is_admin": user.is_admin
            }
        return None
    except Exception as e:
        logger.error(f"Error fetching user info for audit: {e}")
        return None
    finally:
        db.close()


def log_security_event(
    event_type: str,
    description: str,
    user_id: Optional[int] = None,
    ip_address: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
):
    """
    Log security-related events
    
    Args:
        event_type: Type of security event
        description: Description of the event
        user_id: ID of user involved (if applicable)
        ip_address: IP address of the request (if applicable)
        details: Additional security details
    """
    security_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "event_type": event_type,
        "description": description,
        "user_id": user_id,
        "ip_address": ip_address,
        "details": details
    }
    
    # Log to file
    try:
        with open("logs/security.log", "a", encoding="utf-8") as f:
            f.write(json.dumps(security_entry) + "\n")
    except Exception as e:
        logger.error(f"Failed to write to security log: {e}")
    
    # Log to console
    log_msg = f"Security Event: {event_type} - {description}"
    if user_id:
        log_msg += f" (User: {user_id})"
    if ip_address:
        log_msg += f" (IP: {ip_address})"
    
    logger.warning(log_msg)