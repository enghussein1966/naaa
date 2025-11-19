"""
Test suite for file security module
"""
import sys
import os

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), '..')
sys.path.append(backend_path)

from backend.file_security import (
    validate_file_extension,
    validate_file_size,
    sanitize_image,
    sanitize_pdf,
    sanitize_dicom,
    calculate_file_hash,
    validate_and_sanitize_file,
    is_medical_file,
    get_file_category
)


def test_validate_file_extension():
    """Test file extension validation"""
    # Test allowed extensions
    assert validate_file_extension('test.jpg') is True
    assert validate_file_extension('test.png') is True
    assert validate_file_extension('test.pdf') is True
    assert validate_file_extension('test.dcm') is True
    assert validate_file_extension('test.DICOM') is True
    
    # Test disallowed extensions
    assert validate_file_extension('test.exe') is False
    assert validate_file_extension('test.bat') is False
    assert validate_file_extension('test.js') is False


def test_validate_file_size():
    """Test file size validation"""
    # Create test data
    small_data = b'a' * 1000  # 1KB
    large_image = b'a' * (10 * 1024 * 1024 + 1)  # 10MB + 1 byte
    large_pdf = b'a' * (50 * 1024 * 1024 + 1)  # 50MB + 1 byte
    
    # Test small files (should pass)
    assert validate_file_size(small_data, 'test.jpg') is True
    assert validate_file_size(small_data, 'test.pdf') is True
    
    # Test large image files (should fail)
    assert validate_file_size(large_image, 'test.jpg') is False
    
    # Test large PDF files (should fail)
    assert validate_file_size(large_pdf, 'test.pdf') is False


def test_calculate_file_hash():
    """Test file hash calculation"""
    test_data = b'Hello, World!'
    hash_result = calculate_file_hash(test_data)
    
    assert isinstance(hash_result, str)
    assert len(hash_result) == 64  # SHA-256 produces 64-character hex string
    assert hash_result == (
        'dffd6021bb2bd5b0af676290809ec3a53191dd81c7f70a4b28688a362182986f'
    )


def test_is_medical_file():
    """Test medical file detection"""
    assert is_medical_file('test.dcm') is True
    assert is_medical_file('test.DICOM') is True
    assert is_medical_file('test.jpg') is False
    assert is_medical_file('test.pdf') is False


def test_get_file_category():
    """Test file category determination"""
    assert get_file_category('test.jpg') == 'image'
    assert get_file_category('test.png') == 'image'
    assert get_file_category('test.dcm') == 'medical_image'
    assert get_file_category('test.pdf') == 'document'
    assert get_file_category('test.csv') == 'data'
    assert get_file_category('test.json') == 'structured_data'
    assert get_file_category('test.txt') == 'data'
    assert get_file_category('test.unknown') == 'other'


def test_validate_and_sanitize_file():
    """Test file validation and sanitization"""
    # Create test data
    test_data = b'Hello, World!'
    
    # Test valid file
    is_valid, sanitized_data, message = validate_and_sanitize_file(
        test_data, 'test.txt'
    )
    
    assert is_valid is True
    assert sanitized_data == test_data  # Text files aren't sanitized
    assert message == 'File validated and sanitized successfully'
    
    # Test invalid extension
    is_valid, sanitized_data, message = validate_and_sanitize_file(
        test_data, 'test.exe'
    )
    
    assert is_valid is False
    assert sanitized_data is None
    assert message == 'File extension not allowed'


def test_sanitize_image():
    """Test image sanitization"""
    # Create simple test image data (JPEG signature)
    test_image = b'\xff\xd8\xff\xe0\x00\x10JFIF' + b'a' * 1000
    
    # Test sanitization
    sanitized = sanitize_image(test_image)
    
    # Should return data (exact result depends on PIL installation)
    assert sanitized is not None


def test_sanitize_pdf():
    """Test PDF sanitization"""
    # Create simple test PDF data (PDF signature)
    test_pdf = b'%PDF-1.4' + b'a' * 1000
    
    # Test sanitization
    sanitized = sanitize_pdf(test_pdf)
    
    # Should return data
    assert sanitized is not None


def test_sanitize_dicom():
    """Test DICOM sanitization"""
    # Create simple test DICOM data (DICOM signature)
    test_dicom = b'DICM' + b'a' * 1000
    
    # Test sanitization
    sanitized = sanitize_dicom(test_dicom)
    
    # Should return data
    assert sanitized is not None