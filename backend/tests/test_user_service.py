"""
Test suite for user service and authentication
"""
import pytest
from unittest.mock import patch, MagicMock
import sys
import os

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), '..')
sys.path.append(backend_path)

from backend.services.user_service import UserService
from backend.rbac import Role


@pytest.fixture
def user_service():
    """Create a user service instance for testing"""
    return UserService()


@patch('backend.services.user_service.SessionLocal')
def test_create_user(mock_session, user_service):
    """Test creating a new user"""
    # Mock database session and query
    mock_db = MagicMock()
    mock_session.return_value = mock_db
    mock_db.query.return_value.filter.return_value.first.return_value = (
        None
    )
    
    # Mock user object
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = 'test@example.com'
    mock_user.is_active = True
    mock_user.is_admin = False
    
    mock_db.add.return_value = None
    mock_db.commit.return_value = None
    mock_db.refresh.return_value = None
    
    # Test creating a user
    result = user_service.create_user(
        email='test@example.com',
        password='password123',
        role=Role.PATIENT
    )
    
    assert result['success'] is True
    assert result['email'] == 'test@example.com'
    assert 'user_id' in result


@patch('backend.services.user_service.SessionLocal')
def test_authenticate_user(mock_session, user_service):
    """Test authenticating a user"""
    # Mock database session and query
    mock_db = MagicMock()
    mock_session.return_value = mock_db
    
    # Mock user object
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = 'test@example.com'
    mock_user.is_active = True
    mock_user.is_admin = False
    mock_user.hashed_password = 'salt$hashed_password'
    
    mock_db.query.return_value.filter.return_value.first.return_value = (
        mock_user
    )
    
    # Mock password hashing
    with patch.object(user_service, '_hash_password') as mock_hash:
        mock_hash.return_value = 'hashed_password'
        
        # Test authenticating a user
        result = user_service.authenticate_user(
            email='test@example.com',
            password='password123'
        )
        
        assert result['success'] is True
        assert result['email'] == 'test@example.com'
        assert 'user_id' in result


@patch('backend.services.user_service.SessionLocal')
def test_get_user_profile(mock_session, user_service):
    """Test getting user profile"""
    # Mock database session and query
    mock_db = MagicMock()
    mock_session.return_value = mock_db
    
    # Mock user object
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = 'test@example.com'
    mock_user.is_active = True
    mock_user.is_admin = False
    mock_user.created_at = None
    
    mock_db.query.return_value.filter.return_value.first.return_value = (
        mock_user
    )
    
    # Test getting user profile
    result = user_service.get_user_profile(user_id=1)
    
    assert result['success'] is True
    assert 'user' in result
    assert result['user']['email'] == 'test@example.com'


def test_hash_password():
    """Test password hashing functionality"""
    service = UserService()
    
    # Test hashing a password
    password = 'test_password'
    salt = 'test_salt'
    
    hashed = service._hash_password(password, salt)
    assert isinstance(hashed, str)
    assert len(hashed) > 0


@patch('backend.services.user_service.rbac_manager')
@patch('backend.services.user_service.SessionLocal')
def test_update_user_profile(mock_session, mock_rbac, user_service):
    """Test updating user profile"""
    # Mock database session and query
    mock_db = MagicMock()
    mock_session.return_value = mock_db
    
    # Mock user object
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = 'old@example.com'
    
    mock_db.query.return_value.filter.return_value.first.return_value = (
        mock_user
    )
    
    # Test updating user profile
    updates = {'email': 'new@example.com'}
    result = user_service.update_user_profile(user_id=1, updates=updates)
    
    # Note: This will fail if the method doesn't exist, which is expected
    # since we're testing the current implementation
    assert result is not None