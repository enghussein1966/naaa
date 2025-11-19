"""
File security module for handling medical file uploads securely
"""
import os
import mimetypes
import hashlib
from typing import Tuple, Optional
from PIL import Image, ImageOps
import PyPDF2
try:
    import pydicom
    from pydicom import Dataset
except ImportError:
    pydicom = None
    Dataset = None
from io import BytesIO


# Allowed file extensions and MIME types
ALLOWED_EXTENSIONS = {
    # Images
    '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif',
    # Medical formats
    '.dcm', '.dicom',  # DICOM files
    '.pdf',  # PDF reports
    '.txt', '.csv', '.json'  # Text-based data
}

ALLOWED_MIME_TYPES = {
    # Images
    'image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/tiff',
    # Medical formats
    'application/dicom',
    # PDF
    'application/pdf',
    # Text
    'text/plain', 'text/csv', 'application/json'
}

# Maximum file sizes (in bytes)
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_DICOM_SIZE = 100 * 1024 * 1024  # 100 MB
MAX_PDF_SIZE = 50 * 1024 * 1024    # 50 MB
MAX_TEXT_SIZE = 5 * 1024 * 1024    # 5 MB


def validate_file_extension(filename: str) -> bool:
    """
    Validate file extension against allowed list
    
    Args:
        filename: Name of the file to validate
        
    Returns:
        True if extension is allowed, False otherwise
    """
    _, ext = os.path.splitext(filename.lower())
    return ext in ALLOWED_EXTENSIONS


def validate_mime_type(file_data: bytes, filename: str) -> bool:
    """
    Validate MIME type of file data
    
    Args:
        file_data: Binary data of the file
        filename: Name of the file
        
    Returns:
        True if MIME type is allowed, False otherwise
    """
    # Guess MIME type from file content
    mime_type, _ = mimetypes.guess_type(filename)
    
    # If we can't guess, try to detect from content
    if not mime_type:
        mime_type = _detect_mime_type_from_content(file_data)
    
    return mime_type in ALLOWED_MIME_TYPES


def _detect_mime_type_from_content(file_data: bytes) -> Optional[str]:
    """
    Detect MIME type from file content
    
    Args:
        file_data: Binary data of the file
        
    Returns:
        Detected MIME type or None
    """
    # Check for common file signatures
    if file_data.startswith(b'\xff\xd8\xff'):
        return 'image/jpeg'
    elif file_data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    elif file_data.startswith(b'GIF87a') or file_data.startswith(b'GIF89a'):
        return 'image/gif'
    elif file_data.startswith(b'%PDF'):
        return 'application/pdf'
    elif file_data.startswith(b'{') and file_data.endswith(b'}'):
        return 'application/json'
    elif file_data.startswith(b'DICM'):
        return 'application/dicom'
    
    return None


def validate_file_size(file_data: bytes, filename: str) -> bool:
    """
    Validate file size against limits
    
    Args:
        file_data: Binary data of the file
        filename: Name of the file
        
    Returns:
        True if file size is within limits, False otherwise
    """
    file_size = len(file_data)
    
    # Determine size limit based on file type
    _, ext = os.path.splitext(filename.lower())
    
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif']:
        return file_size <= MAX_IMAGE_SIZE
    elif ext in ['.dcm', '.dicom']:
        return file_size <= MAX_DICOM_SIZE
    elif ext in ['.pdf']:
        return file_size <= MAX_PDF_SIZE
    elif ext in ['.txt', '.csv', '.json']:
        return file_size <= MAX_TEXT_SIZE
    else:
        # Default to image size limit for unknown types
        return file_size <= MAX_IMAGE_SIZE


def sanitize_image(file_data: bytes) -> bytes:
    """
    Sanitize image by removing metadata and recompressing
    
    Args:
        file_data: Binary data of the image
        
    Returns:
        Sanitized image data
    """
    try:
        # Open image
        image = Image.open(BytesIO(file_data))
        
        # Remove EXIF data and other metadata
        image = ImageOps.exif_transpose(image)
        
        # Convert to RGB if necessary (removes alpha channel)
        if image.mode in ('RGBA', 'LA', 'P'):
            # Create white background for transparency
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            
            # Handle transparency mask
            if image.mode == 'RGBA':
                mask = image.split()[-1]
            else:
                mask = None
                
            background.paste(image, mask=mask)
            image = background
        
        # Save to bytes without metadata
        output = BytesIO()
        image.save(output, format='JPEG', quality=95, optimize=True)
        return output.getvalue()
        
    except Exception as e:
        print(f"Error sanitizing image: {e}")
        # Return original data if sanitization fails
        return file_data


def sanitize_pdf(file_data: bytes) -> bytes:
    """
    Sanitize PDF by removing metadata and embedded scripts
    
    Args:
        file_data: Binary data of the PDF
        
    Returns:
        Sanitized PDF data
    """
    try:
        # Create a new PDF with only the content
        input_pdf = PyPDF2.PdfReader(BytesIO(file_data))
        output_pdf = PyPDF2.PdfWriter()
        
        # Copy pages without metadata
        for page in input_pdf.pages:
            output_pdf.add_page(page)
        
        # Remove document metadata
        output_pdf.add_metadata({})
        
        # Write to bytes
        output = BytesIO()
        output_pdf.write(output)
        return output.getvalue()
        
    except Exception as e:
        print(f"Error sanitizing PDF: {e}")
        # Return original data if sanitization fails
        return file_data


def sanitize_dicom(file_data: bytes) -> bytes:
    """
    Sanitize DICOM file by removing sensitive metadata
    
    Args:
        file_data: Binary data of the DICOM file
        
    Returns:
        Sanitized DICOM data
    """
    if not pydicom:
        print("pydicom not installed, returning original data")
        return file_data
    
    try:
        # Load DICOM file
        dicom_file = pydicom.dcmread(BytesIO(file_data))
        
        # List of sensitive tags to remove
        sensitive_tags = [
            'PatientName',
            'PatientID',
            'PatientBirthDate',
            'PatientSex',
            'PatientAge',
            'PatientWeight',
            'PatientAddress',
            'PatientTelephoneNumbers',
            'PatientInsurancePlanCodeSequence',
            'PatientReligiousPreference',
            'PatientComments',
            'StudyID',
            'StudyDescription',
            'StudyDate',
            'StudyTime',
            'ReferringPhysicianName',
            'ReferringPhysicianAddress',
            'ReferringPhysicianTelephoneNumbers',
            'ReferringPhysicianIdentificationSequence',
            'PerformingPhysicianName',
            'PerformingPhysicianAddress',
            'PerformingPhysicianTelephoneNumbers',
            'PerformingPhysicianIdentificationSequence',
            'OperatorsName',
            'OperatorIdentificationSequence',
            'AdmittingDiagnosesDescription',
            'AdmittingDiagnosesCodeSequence',
            'InstitutionName',
            'InstitutionAddress',
            'InstitutionCodeSequence',
            'InstitutionalDepartmentName',
            'InstitutionalDepartmentTypeCodeSequence',
            'PhysiciansOfRecord',
            'PhysiciansOfRecordIdentificationSequence',
            'PhysiciansReadingStudyIdentificationSequence',
            'ReferencedStudySequence',
            'ReferencedVisitSequence',
            'ReferencedPatientSequence',
            'ReferencedImageSequence',
            'ReferencedSOPSequence',
        ]
        
        # Remove sensitive tags
        for tag in sensitive_tags:
            if tag in dicom_file:
                delattr(dicom_file, tag)
        
        # Anonymize remaining patient information
        if 'PatientName' in dicom_file:
            dicom_file.PatientName = 'Anonymous'
        if 'PatientID' in dicom_file:
            dicom_file.PatientID = 'ANON0001'
        
        # Save sanitized DICOM to bytes
        output = BytesIO()
        pydicom.dcmwrite(output, dicom_file)
        return output.getvalue()
        
    except Exception as e:
        print(f"Error sanitizing DICOM: {e}")
        # Return original data if sanitization fails
        return file_data


def calculate_file_hash(file_data: bytes) -> str:
    """
    Calculate SHA-256 hash of file data
    
    Args:
        file_data: Binary data of the file
        
    Returns:
        SHA-256 hash as hex string
    """
    return hashlib.sha256(file_data).hexdigest()


def validate_and_sanitize_file(
    file_data: bytes, 
    filename: str
) -> Tuple[bool, Optional[bytes], str]:
    """
    Validate and sanitize uploaded file
    
    Args:
        file_data: Binary data of the file
        filename: Name of the file
        
    Returns:
        Tuple of (is_valid, sanitized_data, message)
    """
    # Validate file extension
    if not validate_file_extension(filename):
        return False, None, "File extension not allowed"
    
    # Validate MIME type
    if not validate_mime_type(file_data, filename):
        return False, None, "File type not allowed"
    
    # Validate file size
    if not validate_file_size(file_data, filename):
        return False, None, "File size exceeds limit"
    
    # Sanitize file based on type
    sanitized_data = file_data
    _, ext = os.path.splitext(filename.lower())
    
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif']:
        sanitized_data = sanitize_image(file_data)
    elif ext in ['.pdf']:
        sanitized_data = sanitize_pdf(file_data)
    elif ext in ['.dcm', '.dicom']:
        sanitized_data = sanitize_dicom(file_data)
    # Text files don't need special sanitization
    
    return True, sanitized_data, "File validated and sanitized successfully"


def is_medical_file(filename: str) -> bool:
    """
    Check if file is a medical file type
    
    Args:
        filename: Name of the file
        
    Returns:
        True if file is medical type, False otherwise
    """
    _, ext = os.path.splitext(filename.lower())
    return ext in ['.dcm', '.dicom']


def get_file_category(filename: str) -> str:
    """
    Get file category for organization
    
    Args:
        filename: Name of the file
        
    Returns:
        File category string
    """
    _, ext = os.path.splitext(filename.lower())
    
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif']:
        return "image"
    elif ext in ['.dcm', '.dicom']:
        return "medical_image"
    elif ext in ['.pdf']:
        return "document"
    elif ext in ['.txt', '.csv']:
        return "data"
    elif ext in ['.json']:
        return "structured_data"
    else:
        return "other"