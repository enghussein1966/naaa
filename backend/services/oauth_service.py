"""
OAuth2 Service for Gmail, Yahoo, and GitHub authentication
"""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import requests
import json
from urllib.parse import urlencode
import os

from ..models_advanced_auth import User, OAuthAccount, OAuthConfig, AuthProvider, LoginHistory
from ..database import SessionLocal
from ..security import create_access_token
from ..utils.logger import logger
from ..validators.email_validator import email_validator


class OAuthService:
    """Service for handling OAuth authentication"""
    
    # OAuth provider configurations
    PROVIDERS = {
        AuthProvider.GMAIL: {
            "name": "Google",
            "authorization_url": "https://accounts.google.com/o/oauth2/v2/auth",
            "token_url": "https://oauth2.googleapis.com/token",
            "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
            "scopes": ["openid", "email", "profile"],
        },
        AuthProvider.YAHOO: {
            "name": "Yahoo",
            "authorization_url": "https://api.login.yahoo.com/oauth2/request_auth",
            "token_url": "https://api.login.yahoo.com/oauth2/get_token",
            "userinfo_url": "https://api.login.yahoo.com/openid/v1/userinfo",
            "scopes": ["openid", "email", "profile"],
        },
        AuthProvider.GITHUB: {
            "name": "GitHub",
            "authorization_url": "https://github.com/login/oauth/authorize",
            "token_url": "https://github.com/login/oauth/access_token",
            "userinfo_url": "https://api.github.com/user",
            "scopes": ["read:user", "user:email"],
        },
    }
    
    def __init__(self):
        """Initialize OAuth service"""
        self.db = None
    
    def get_authorization_url(
        self,
        provider: AuthProvider,
        redirect_uri: str,
        state: str
    ) -> Dict[str, Any]:
        """
        Get OAuth authorization URL
        
        Args:
            provider: OAuth provider
            redirect_uri: Callback URL
            state: Random state for CSRF protection
            
        Returns:
            Dictionary with authorization URL and state
        """
        try:
            self.db = SessionLocal()
            
            # Get provider config from database
            config = self.db.query(OAuthConfig).filter(
                OAuthConfig.provider == provider,
                OAuthConfig.is_active == True
            ).first()
            
            if not config:
                # Use default configuration
                provider_config = self.PROVIDERS.get(provider)
                if not provider_config:
                    return {
                        'success': False,
                        'error': f'Provider {provider.value} not supported'
                    }
                
                # Get from environment variables
                client_id = os.getenv(f"{provider.value.upper()}_CLIENT_ID")
                if not client_id:
                    return {
                        'success': False,
                        'error': f'{provider.value} client ID not configured'
                    }
                
                authorization_url = provider_config["authorization_url"]
                scopes = provider_config["scopes"]
            else:
                client_id = config.client_id
                authorization_url = config.authorization_url
                scopes = config.scopes.split(",")
            
            # Build authorization URL
            params = {
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": " ".join(scopes),
                "state": state,
            }
            
            # GitHub specific
            if provider == AuthProvider.GITHUB:
                params["allow_signup"] = "true"
            
            # Google specific
            if provider == AuthProvider.GMAIL:
                params["access_type"] = "offline"
                params["prompt"] = "consent"
            
            auth_url = f"{authorization_url}?{urlencode(params)}"
            
            return {
                'success': True,
                'authorization_url': auth_url,
                'state': state,
                'provider': provider.value
            }
            
        except Exception as e:
            logger.error(f"Error getting authorization URL: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def exchange_code_for_token(
        self,
        provider: AuthProvider,
        code: str,
        redirect_uri: str
    ) -> Dict[str, Any]:
        """
        Exchange authorization code for access token
        
        Args:
            provider: OAuth provider
            code: Authorization code
            redirect_uri: Callback URL
            
        Returns:
            Dictionary with tokens
        """
        try:
            self.db = SessionLocal()
            
            # Get provider config
            config = self.db.query(OAuthConfig).filter(
                OAuthConfig.provider == provider,
                OAuthConfig.is_active == True
            ).first()
            
            if not config:
                # Use environment variables
                client_id = os.getenv(f"{provider.value.upper()}_CLIENT_ID")
                client_secret = os.getenv(f"{provider.value.upper()}_CLIENT_SECRET")
                token_url = self.PROVIDERS[provider]["token_url"]
            else:
                client_id = config.client_id
                client_secret = config.client_secret
                token_url = config.token_url
            
            # Exchange code for token
            data = {
                "client_id": client_id,
                "client_secret": client_secret,
                "code": code,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            }
            
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
            }
            
            response = requests.post(token_url, data=data, headers=headers, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Token exchange failed: {response.text}")
                return {
                    'success': False,
                    'error': 'Failed to exchange code for token'
                }
            
            token_data = response.json()
            
            return {
                'success': True,
                'access_token': token_data.get('access_token'),
                'refresh_token': token_data.get('refresh_token'),
                'expires_in': token_data.get('expires_in'),
                'token_type': token_data.get('token_type')
            }
            
        except Exception as e:
            logger.error(f"Error exchanging code for token: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()
    
    def get_user_info(
        self,
        provider: AuthProvider,
        access_token: str
    ) -> Dict[str, Any]:
        """
        Get user information from OAuth provider
        
        Args:
            provider: OAuth provider
            access_token: Access token
            
        Returns:
            Dictionary with user information
        """
        try:
            # Get userinfo URL
            userinfo_url = self.PROVIDERS[provider]["userinfo_url"]
            
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            }
            
            response = requests.get(userinfo_url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Failed to get user info: {response.text}")
                return {
                    'success': False,
                    'error': 'Failed to get user information'
                }
            
            user_data = response.json()
            
            # Normalize user data based on provider
            if provider == AuthProvider.GMAIL:
                normalized_data = {
                    'provider_user_id': user_data.get('id'),
                    'email': user_data.get('email'),
                    'full_name': user_data.get('name'),
                    'avatar_url': user_data.get('picture'),
                    'email_verified': user_data.get('verified_email', False)
                }
            elif provider == AuthProvider.YAHOO:
                normalized_data = {
                    'provider_user_id': user_data.get('sub'),
                    'email': user_data.get('email'),
                    'full_name': user_data.get('name'),
                    'avatar_url': user_data.get('picture'),
                    'email_verified': user_data.get('email_verified', False)
                }
            elif provider == AuthProvider.GITHUB:
                # GitHub might need separate email request
                email = user_data.get('email')
                if not email:
                    email_response = requests.get(
                        "https://api.github.com/user/emails",
                        headers=headers,
                        timeout=10
                    )
                    if email_response.status_code == 200:
                        emails = email_response.json()
                        primary_email = next((e for e in emails if e.get('primary')), None)
                        if primary_email:
                            email = primary_email.get('email')
                
                normalized_data = {
                    'provider_user_id': str(user_data.get('id')),
                    'email': email,
                    'full_name': user_data.get('name'),
                    'avatar_url': user_data.get('avatar_url'),
                    'email_verified': True  # GitHub emails are verified
                }
            else:
                normalized_data = user_data
            
            return {
                'success': True,
                'user_data': normalized_data,
                'raw_data': user_data
            }
            
        except Exception as e:
            logger.error(f"Error getting user info: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def authenticate_or_create_user(
        self,
        provider: AuthProvider,
        access_token: str,
        refresh_token: Optional[str],
        expires_in: Optional[int],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Authenticate user with OAuth or create new account
        
        Args:
            provider: OAuth provider
            access_token: Access token
            refresh_token: Refresh token (optional)
            expires_in: Token expiration time in seconds
            ip_address: User's IP address
            user_agent: User's browser user agent
            
        Returns:
            Dictionary with authentication result
        """
        self.db = None
        try:
            self.db = SessionLocal()
            
            # Get user info from provider
            user_info_result = self.get_user_info(provider, access_token)
            if not user_info_result['success']:
                return user_info_result
            
            user_data = user_info_result['user_data']
            provider_user_id = user_data['provider_user_id']
            email = user_data.get('email')
            
            # Validate email domain
            if email:
                email_validation = email_validator.validate_email(email)
                if not email_validation['valid']:
                    return {
                        'success': False,
                        'error': email_validation['message'],
                        'error_en': email_validation['message_en'],
                        'reason': email_validation['reason'],
                        'provider': provider.value
                    }
            
            # Check if OAuth account exists
            oauth_account = self.db.query(OAuthAccount).filter(
                OAuthAccount.provider == provider,
                OAuthAccount.provider_user_id == provider_user_id
            ).first()
            
            if oauth_account:
                # Update existing OAuth account
                oauth_account.access_token = access_token
                oauth_account.refresh_token = refresh_token
                if expires_in:
                    oauth_account.token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                oauth_account.profile_data = json.dumps(user_info_result['raw_data'])
                oauth_account.updated_at = datetime.utcnow()
                
                user = oauth_account.user
                user.last_login = datetime.utcnow()
                
                self.db.commit()
                
                message = "Login successful"
            else:
                # Check if user exists with this email
                user = None
                if email:
                    user = self.db.query(User).filter(User.email == email).first()
                
                if not user:
                    # Create new user
                    user = User(
                        email=email,
                        full_name=user_data.get('full_name'),
                        avatar_url=user_data.get('avatar_url'),
                        is_verified=user_data.get('email_verified', False),
                        is_active=True,
                        last_login=datetime.utcnow()
                    )
                    self.db.add(user)
                    self.db.flush()
                    
                    message = "Account created successfully"
                else:
                    user.last_login = datetime.utcnow()
                    message = "Account linked successfully"
                
                # Create OAuth account
                oauth_account = OAuthAccount(
                    user_id=user.id,
                    provider=provider,
                    provider_user_id=provider_user_id,
                    provider_email=email,
                    access_token=access_token,
                    refresh_token=refresh_token,
                    token_expires_at=datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None,
                    profile_data=json.dumps(user_info_result['raw_data'])
                )
                self.db.add(oauth_account)
                self.db.commit()
            
            # Log login
            login_record = LoginHistory(
                user_id=user.id,
                auth_provider=provider,
                ip_address=ip_address,
                user_agent=user_agent,
                success=True
            )
            self.db.add(login_record)
            self.db.commit()
            
            # Create JWT token
            token_data = {
                "sub": str(user.id),
                "email": user.email,
                "provider": provider.value
            }
            jwt_token = create_access_token(token_data)
            
            return {
                'success': True,
                'user_id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'avatar_url': user.avatar_url,
                'access_token': jwt_token,
                'message': message
            }
            
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            if self.db:
                self.db.rollback()
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if self.db:
                self.db.close()


# Global OAuth service instance
oauth_service = OAuthService()
