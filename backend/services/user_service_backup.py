"""
User Service for Medical AI System
"""
from typing import Dict, Any
from ..models import User
from ..database import SessionLocal
from ..logging_config import logger
from ..rbac import rbac_manager, Role
import hashlib
import secrets


class UserService:
    """Service for handling user operations"""
    
    def __init__(self):
        """Initialize user service"""
        pass
    
    def create_user(
        self, 
        email: str, 
        password: str,
        role: Role = Role.PATIENT
    ) -> Dict[str, Any]:
        """
        Create a new user
        
        Args:
            email: User's email address
            password: User's password
            role: User's role
            
        Returns:
            Dictionary with user creation result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == email).first()
            if existing_user:
                return {
                    'success': False,
                    'error': 'User with this email already exists'
                }
            
            # Hash password
            salt = secrets.token_hex(16)
            password_hash = self._hash_password(password, salt)
            
            # Create new user
            user = User(
                email=email,
                hashed_password=f"{salt}${password_hash}",
                is_active=True,
                is_admin=(role == Role.ADMIN)
            )
            
            db.add(user)
            db.commit()
            db.refresh(user)
            
            # Log the action
            logger.info(f"User created: {user.email} (ID: {user.id})")
            
            return {
                'success': True,
                'user_id': user.id,
                'email': user.email,
                'message': 'User created successfully'
            }
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def authenticate_user(
        self, 
        email: str, 
        password: str
    ) -> Dict[str, Any]:
        """
        Authenticate a user
        
        Args:
            email: User's email address
            password: User's password
            
        Returns:
            Dictionary with authentication result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Find user
            user = db.query(User).filter(User.email == email).first()
            if not user:
                return {
                    'success': False,
                    'error': 'Invalid email or password'
                }
            
            # Check if user is active
            if not user.is_active:
                return {
                    'success': False,
                    'error': 'User account is deactivated'
                }
            
            # Verify password
            salt, stored_hash = user.hashed_password.split('$')
            password_hash = self._hash_password(password, salt)
            
            if password_hash != stored_hash:
                return {
                    'success': False,
                    'error': 'Invalid email or password'
                }
            
            # Get user roles
            roles = rbac_manager.get_user_roles(user.id)
            
            # Log the action
            logger.info(f"User authenticated: {user.email} (ID: {user.id})")
            
            return {
                'success': True,
                'user_id': user.id,
                'email': user.email,
                'roles': [role.value for role in roles],
                'message': 'Authentication successful'
            }
            
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def get_user_profile(self, user_id: int) -> Dict[str, Any]:
        """
        Get user profile information
        
        Args:
            user_id: ID of the user
            
        Returns:
            Dictionary with user profile information
        """
        db = None
        try:
            db = SessionLocal()
            
            # Find user
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    'success': False,
                    'error': 'User not found'
                }
            
            # Get user roles
            roles = rbac_manager.get_user_roles(user.id)
            
            # Format created_at
            created_at = None
            if user.created_at:
                created_at = user.created_at.isoformat()
            
            return {
                'success': True,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'is_active': user.is_active,
                    'is_admin': user.is_admin,
                    'roles': [role.value for role in roles],
                    'created_at': created_at
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def update_user_profile(
        self, 
        user_id: int, 
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update user profile information
        
        Args:
            user_id: ID of the user
            updates: Dictionary of fields to update
            
        Returns:
            Dictionary with update result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Find user
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    'success': False,
                    'error': 'User not found'
                }
            
            # Update allowed fields
            allowed_fields = ['email']
            for field, value in updates.items():
                if field in allowed_fields:
                    setattr(user, field, value)
            
            db.commit()
            db.refresh(user)
            
            # Log the action
            logger.info(f"User profile updated: {user.email} (ID: {user.id})")
            
            return {
                'success': True,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'is_active': user.is_active,
                    'is_admin': user.is_admin
                },
                'message': 'Profile updated successfully'
            }
            
        except Exception as e:
            logger.error(f"Error updating user profile: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def change_user_password(
        self, 
        user_id: int, 
        old_password: str, 
        new_password: str
    ) -> Dict[str, Any]:
        """
        Change user password
        
        Args:
            user_id: ID of the user
            old_password: Current password
            new_password: New password
            
        Returns:
            Dictionary with password change result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Find user
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    'success': False,
                    'error': 'User not found'
                }
            
            # Verify old password
            salt, stored_hash = user.hashed_password.split('$')
            old_password_hash = self._hash_password(old_password, salt)
            
            if old_password_hash != stored_hash:
                return {
                    'success': False,
                    'error': 'Invalid current password'
                }
            
            # Hash new password
            new_salt = secrets.token_hex(16)
            new_password_hash = self._hash_password(new_password, new_salt)
            user.hashed_password = f"{new_salt}${new_password_hash}"
            
            db.commit()
            
            # Log the action
            logger.info(f"User password changed: {user.email} (ID: {user.id})")
            
            return {
                'success': True,
                'message': 'Password changed successfully'
            }
            
        except Exception as e:
            logger.error(f"Error changing user password: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def _hash_password(self, password: str, salt: str) -> str:
        """
        Hash password with salt
        
        Args:
            password: Plain text password
            salt: Salt for hashing
            
        Returns:
            Hashed password
        """
        return hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        ).hex()


# Global user service instance
user_service = UserService()