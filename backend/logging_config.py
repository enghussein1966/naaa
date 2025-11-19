"""
Centralized logging configuration for the Medical AI System
"""
import logging
import logging.handlers
import os
import smtplib
import requests
from datetime import datetime
from typing import Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class MedicalAILogger:
    """Centralized logging system for Medical AI System"""
    
    def __init__(
        self, 
        name: str = "medical_ai", 
        log_level: int = logging.INFO
    ):
        """Initialize the logger"""
        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers()
    
    def _setup_handlers(self):
        """Set up logging handlers"""
        # Create logs directory if it doesn't exist
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # File handler with rotation
        log_file = os.path.join(
            "logs", 
            f"medical_ai_{datetime.now().strftime('%Y%m%d')}.log"
        )
        file_handler = logging.handlers.TimedRotatingFileHandler(
            log_file,
            when="midnight",
            interval=1,
            backupCount=7  # Keep 7 days of logs
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
    
    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
        # Send alert notifications for critical errors
        if "critical" in message.lower() or "fatal" in message.lower():
            self._send_alerts(message, "ERROR")
    
    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)
    
    def critical(self, message: str):
        """Log critical message"""
        self.logger.critical(message)
        # Send alert notifications
        self._send_alerts(message, "CRITICAL")
    
    def exception(self, message: str):
        """Log exception with traceback"""
        self.logger.exception(message)
        # Send alert notifications
        self._send_alerts(message, "EXCEPTION")
    
    def _send_alerts(self, message: str, level: str):
        """Send alert notifications via email and Slack"""
        try:
            # Send email alert if configured
            smtp_server = os.getenv('SMTP_SERVER')
            smtp_port = os.getenv('SMTP_PORT', 587)
            smtp_user = os.getenv('SMTP_USER')
            smtp_password = os.getenv('SMTP_PASSWORD')
            alert_email = os.getenv('ALERT_EMAIL')
            
            if smtp_server and smtp_user and smtp_password and alert_email:
                self._send_email_alert(
                    message, level, smtp_server, int(str(smtp_port)), 
                    smtp_user, smtp_password, alert_email
                )
            
            # Send Slack alert if webhook URL is configured
            slack_webhook_url = os.getenv('SLACK_WEBHOOK_URL')
            if slack_webhook_url:
                self._send_slack_alert(message, level, slack_webhook_url)
                
        except Exception as e:
            # Log the error but don't let alerting failures break the main flow
            self.logger.error(f"Failed to send alerts: {e}")
    
    def _send_email_alert(
        self, message: str, level: str, smtp_server: str, 
        smtp_port: int, smtp_user: str, smtp_password: str, 
        alert_email: str
    ):
        """Send email alert"""
        try:
            msg = MIMEMultipart()
            msg['From'] = smtp_user
            msg['To'] = alert_email
            msg['Subject'] = f"Medical AI System Alert - {level}"
            
            body = f"""Medical AI System Alert
\nLevel: {level}
Message: {message}
Time: {datetime.now().isoformat()}
\nThis is an automated alert from the Medical AI System."""
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            server = smtplib.SMTP(smtp_server, int(smtp_port))
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
            server.quit()
            
        except Exception as e:
            self.logger.error(f"Failed to send email alert: {e}")
    
    def _send_slack_alert(self, message: str, level: str, webhook_url: str):
        """Send Slack alert via webhook"""
        try:
            payload = {
                "text": f"Medical AI System Alert - {level}",
                "attachments": [
                    {
                        "color": (
                            "danger" if level in [
                                "ERROR", "CRITICAL", "EXCEPTION"
                            ] 
                            else "warning"
                        ),
                        "fields": [
                            {
                                "title": "Level",
                                "value": level,
                                "short": True
                            },
                            {
                                "title": "Message",
                                "value": message,
                                "short": False
                            },
                            {
                                "title": "Time",
                                "value": datetime.now().isoformat(),
                                "short": True
                            }
                        ]
                    }
                ]
            }
            
            response = requests.post(webhook_url, json=payload)
            response.raise_for_status()
            
        except Exception as e:
            self.logger.error(f"Failed to send Slack alert: {e}")


# Global logger instance
logger = MedicalAILogger()


def log_user_action(
    user_id: str, 
    action: str, 
    details: Optional[str] = None,
    severity: str = "info"
):
    """Log user actions for audit trail"""
    log_message = f"User {user_id} performed action: {action}"
    if details:
        log_message += f" - Details: {details}"
    
    if severity == "error":
        logger.error(log_message)
    elif severity == "warning":
        logger.warning(log_message)
    else:
        logger.info(log_message)


def log_model_inference(
    model_name: str,
    input_data: dict,
    result: dict,
    duration: float
):
    """Log model inference for performance monitoring"""
    log_message = (
        f"Model {model_name} inference completed - "
        f"Duration: {duration:.2f}s - "
        f"Input size: {len(input_data)} - "
        f"Confidence: {result.get('confidence', 'N/A')}"
    )
    logger.info(log_message)


def log_file_upload(
    user_id: str,
    filename: str,
    file_size: int,
    file_type: str,
    success: bool
):
    """Log file upload attempts"""
    status = "successful" if success else "failed"
    log_message = (
        f"File upload {status} - "
        f"User: {user_id} - "
        f"File: {filename} - "
        f"Size: {file_size} bytes - "
        f"Type: {file_type}"
    )
    if success:
        logger.info(log_message)
    else:
        logger.error(log_message)