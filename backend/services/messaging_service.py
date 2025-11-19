"""
Messaging Service for SMS, Email, and Notifications
Handles sending and receiving messages between users
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
import requests
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from ..models_advanced_auth import (
    User, Message, MessageType, MessageStatus,
    SMSProvider, EmailProvider
)
from ..database import SessionLocal
from ..utils.logger import logger


class MessagingService:
    """Service for handling all messaging operations"""
    
    def __init__(self):
        """Initialize messaging service"""
        self.db = None
    
    def send_sms(
        self,
        receiver_id: int,
        phone_number: str,
        message: str,
        sender_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Send SMS message
        
        Args:
            receiver_id: Receiver user ID
            phone_number: Phone number to send to
            message: Message text
            sender_id: Sender user ID (optional)
            
        Returns:
            Dictionary with result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            # Create message record
            msg = Message(
                sender_id=sender_id,
                receiver_id=receiver_id,
                message_type=MessageType.SMS,
                body=message,
                phone_number=phone_number,
                status=MessageStatus.PENDING
            )
            self.db.add(msg)
            self.db.commit()
            self.db.refresh(msg)
            
            # Send SMS
            sms_result = self._send_sms_via_provider(phone_number, message)
            
            if sms_result['success']:
                msg.status = MessageStatus.SENT
                msg.sent_at = datetime.utcnow()
                msg.provider_message_id = sms_result.get('message_id')
                msg.provider_name = sms_result.get('provider_name')
            else:
                msg.status = MessageStatus.FAILED
                msg.error_message = sms_result.get('error')
            
            self.db.commit()
            
            return {
                'success': sms_result['success'],
                'message_id': msg.id,
                'status': msg.status.value,
                'error': sms_result.get('error')
            }
            
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def send_email(
        self,
        receiver_id: int,
        email_address: str,
        subject: str,
        body: str,
        sender_id: Optional[int] = None,
        html_body: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send email message
        
        Args:
            receiver_id: Receiver user ID
            email_address: Email address to send to
            subject: Email subject
            body: Email body (plain text)
            sender_id: Sender user ID (optional)
            html_body: HTML version of body (optional)
            
        Returns:
            Dictionary with result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            # Create message record
            msg = Message(
                sender_id=sender_id,
                receiver_id=receiver_id,
                message_type=MessageType.EMAIL,
                subject=subject,
                body=body,
                email_address=email_address,
                status=MessageStatus.PENDING
            )
            self.db.add(msg)
            self.db.commit()
            self.db.refresh(msg)
            
            # Send email
            email_result = self._send_email_via_provider(
                email_address,
                subject,
                body,
                html_body
            )
            
            if email_result['success']:
                msg.status = MessageStatus.SENT
                msg.sent_at = datetime.utcnow()
                msg.provider_message_id = email_result.get('message_id')
                msg.provider_name = email_result.get('provider_name')
            else:
                msg.status = MessageStatus.FAILED
                msg.error_message = email_result.get('error')
            
            self.db.commit()
            
            return {
                'success': email_result['success'],
                'message_id': msg.id,
                'status': msg.status.value,
                'error': email_result.get('error')
            }
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def send_notification(
        self,
        receiver_id: int,
        subject: str,
        body: str,
        sender_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Send in-app notification
        
        Args:
            receiver_id: Receiver user ID
            subject: Notification subject
            body: Notification body
            sender_id: Sender user ID (optional)
            
        Returns:
            Dictionary with result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            # Create notification
            notification = Message(
                sender_id=sender_id,
                receiver_id=receiver_id,
                message_type=MessageType.NOTIFICATION,
                subject=subject,
                body=body,
                status=MessageStatus.SENT,
                sent_at=datetime.utcnow()
            )
            self.db.add(notification)
            self.db.commit()
            self.db.refresh(notification)
            
            return {
                'success': True,
                'notification_id': notification.id,
                'message': 'Notification sent successfully'
            }
            
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def get_user_messages(
        self,
        user_id: int,
        message_type: Optional[MessageType] = None,
        unread_only: bool = False,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Get messages for a user
        
        Args:
            user_id: User ID
            message_type: Filter by message type (optional)
            unread_only: Get only unread messages
            limit: Maximum number of messages
            offset: Offset for pagination
            
        Returns:
            Dictionary with messages
        """
        try:
            self.db = SessionLocal()
            
            # Build query
            query = self.db.query(Message).filter(
                Message.receiver_id == user_id
            )
            
            if message_type:
                query = query.filter(Message.message_type == message_type)
            
            if unread_only:
                query = query.filter(Message.read_at.is_(None))
            
            # Get total count
            total = query.count()
            
            # Get messages
            messages = query.order_by(
                Message.created_at.desc()
            ).limit(limit).offset(offset).all()
            
            messages_list = [
                {
                    'id': m.id,
                    'sender_id': m.sender_id,
                    'message_type': m.message_type.value,
                    'subject': m.subject,
                    'body': m.body,
                    'status': m.status.value,
                    'sent_at': m.sent_at.isoformat() if m.sent_at else None,
                    'read_at': m.read_at.isoformat() if m.read_at else None,
                    'created_at': m.created_at.isoformat()
                }
                for m in messages
            ]
            
            return {
                'success': True,
                'messages': messages_list,
                'total': total,
                'limit': limit,
                'offset': offset
            }
            
        except Exception as e:
            logger.error(f"Error getting messages: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def mark_as_read(self, message_id: int, user_id: int) -> Dict[str, Any]:
        """
        Mark message as read
        
        Args:
            message_id: Message ID
            user_id: User ID (for verification)
            
        Returns:
            Dictionary with result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            message = self.db.query(Message).filter(
                Message.id == message_id,
                Message.receiver_id == user_id
            ).first()
            
            if not message:
                return {
                    'success': False,
                    'error': 'Message not found'
                }
            
            if not message.read_at:
                message.read_at = datetime.utcnow()
                message.status = MessageStatus.READ
                self.db.commit()
            
            return {
                'success': True,
                'message': 'Message marked as read'
            }
            
        except Exception as e:
            logger.error(f"Error marking message as read: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def get_unread_count(self, user_id: int) -> Dict[str, Any]:
        """
        Get count of unread messages
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with counts
        """
        try:
            self.db = SessionLocal()
            
            total_unread = self.db.query(Message).filter(
                Message.receiver_id == user_id,
                Message.read_at.is_(None)
            ).count()
            
            sms_unread = self.db.query(Message).filter(
                Message.receiver_id == user_id,
                Message.message_type == MessageType.SMS,
                Message.read_at.is_(None)
            ).count()
            
            email_unread = self.db.query(Message).filter(
                Message.receiver_id == user_id,
                Message.message_type == MessageType.EMAIL,
                Message.read_at.is_(None)
            ).count()
            
            notification_unread = self.db.query(Message).filter(
                Message.receiver_id == user_id,
                Message.message_type == MessageType.NOTIFICATION,
                Message.read_at.is_(None)
            ).count()
            
            return {
                'success': True,
                'total_unread': total_unread,
                'sms_unread': sms_unread,
                'email_unread': email_unread,
                'notification_unread': notification_unread
            }
            
        except Exception as e:
            logger.error(f"Error getting unread count: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def _send_sms_via_provider(self, phone_number: str, message: str) -> Dict[str, Any]:
        """Send SMS using configured provider"""
        try:
            self.db = SessionLocal()
            
            # Get active provider
            provider = self.db.query(SMSProvider).filter(
                SMSProvider.is_active == True
            ).order_by(SMSProvider.priority.desc()).first()
            
            if not provider:
                # Development mode
                logger.info(f"[DEV] SMS to {phone_number}: {message}")
                return {
                    'success': True,
                    'message_id': f"dev_{datetime.utcnow().timestamp()}",
                    'provider_name': 'development'
                }
            
            # Use Twilio as example
            if provider.name.lower() == "twilio":
                url = f"https://api.twilio.com/2010-04-01/Accounts/{provider.api_key}/Messages.json"
                
                response = requests.post(
                    url,
                    data={
                        "To": phone_number,
                        "From": provider.sender_id,
                        "Body": message
                    },
                    auth=(provider.api_key, provider.api_secret),
                    timeout=10
                )
                
                if response.status_code == 201:
                    result = response.json()
                    return {
                        'success': True,
                        'message_id': result.get('sid'),
                        'provider_name': 'Twilio'
                    }
            
            return {
                'success': False,
                'error': 'SMS provider not configured'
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
    
    def _send_email_via_provider(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send email using configured provider"""
        try:
            self.db = SessionLocal()
            
            # Get active provider
            provider = self.db.query(EmailProvider).filter(
                EmailProvider.is_active == True
            ).order_by(EmailProvider.priority.desc()).first()
            
            if not provider:
                # Try SMTP from environment
                smtp_host = os.getenv("SMTP_HOST")
                smtp_port = int(os.getenv("SMTP_PORT", "587"))
                smtp_user = os.getenv("SMTP_USER")
                smtp_pass = os.getenv("SMTP_PASSWORD")
                from_email = os.getenv("SMTP_FROM_EMAIL", smtp_user)
                
                if smtp_host and smtp_user and smtp_pass:
                    return self._send_via_smtp(
                        to_email,
                        subject,
                        body,
                        html_body,
                        smtp_host,
                        smtp_port,
                        smtp_user,
                        smtp_pass,
                        from_email
                    )
                
                # Development mode
                logger.info(f"[DEV] Email to {to_email}: {subject}")
                return {
                    'success': True,
                    'message_id': f"dev_{datetime.utcnow().timestamp()}",
                    'provider_name': 'development'
                }
            
            # Use SMTP if configured
            if provider.smtp_host:
                return self._send_via_smtp(
                    to_email,
                    subject,
                    body,
                    html_body,
                    provider.smtp_host,
                    provider.smtp_port,
                    provider.smtp_username,
                    provider.smtp_password,
                    provider.from_email
                )
            
            return {
                'success': False,
                'error': 'Email provider not configured'
            }
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def _send_via_smtp(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str],
        smtp_host: str,
        smtp_port: int,
        smtp_user: str,
        smtp_pass: str,
        from_email: str
    ) -> Dict[str, Any]:
        """Send email via SMTP"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = from_email
            msg['To'] = to_email
            
            # Add plain text
            text_part = MIMEText(body, 'plain', 'utf-8')
            msg.attach(text_part)
            
            # Add HTML if provided
            if html_body:
                html_part = MIMEText(html_body, 'html', 'utf-8')
                msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            
            return {
                'success': True,
                'message_id': f"smtp_{datetime.utcnow().timestamp()}",
                'provider_name': 'SMTP'
            }
            
        except Exception as e:
            logger.error(f"SMTP error: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# Global messaging service instance
messaging_service = MessagingService()
