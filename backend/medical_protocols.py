"""
Medical protocols support for DICOM and HL7 integration
"""
import os
# import json
from datetime import datetime
from typing import Dict, Any, List, Optional
try:
    import pydicom
    from pydicom import Dataset
    from pydicom.uid import UID
except ImportError:
    pydicom = None
    Dataset = None
    UID = None

try:
    import hl7
except ImportError:
    hl7 = None

from .logging_config import logger
from .file_security import validate_and_sanitize_file


class DICOMHandler:
    """Handler for DICOM protocol integration"""
    
    def __init__(self):
        """Initialize DICOM handler"""
        if not pydicom:
            logger.warning("pydicom not installed, DICOM support disabled")
    
    def load_dicom_file(self, file_path: str) -> Optional[Dataset]:
        """
        Load DICOM file
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            DICOM dataset or None if failed
        """
        if not pydicom:
            logger.error("pydicom not installed")
            return None
        
        try:
            dataset = pydicom.dcmread(file_path)
            logger.info(f"DICOM file loaded: {file_path}")
            return dataset
        except Exception as e:
            logger.error(f"Error loading DICOM file {file_path}: {e}")
            return None
    
    def extract_patient_info(self, dataset: Dataset) -> Dict[str, Any]:
        """
        Extract patient information from DICOM dataset
        
        Args:
            dataset: DICOM dataset
            
        Returns:
            Dictionary with patient information
        """
        if not dataset:
            return {}
        
        patient_info = {}
        
        # Extract common patient fields
        patient_fields = [
            'PatientName',
            'PatientID',
            'PatientBirthDate',
            'PatientSex',
            'PatientAge',
            'PatientWeight',
            'PatientSize'
        ]
        
        for field in patient_fields:
            if field in dataset:
                patient_info[field] = str(getattr(dataset, field))
        
        return patient_info
    
    def extract_study_info(self, dataset: Dataset) -> Dict[str, Any]:
        """
        Extract study information from DICOM dataset
        
        Args:
            dataset: DICOM dataset
            
        Returns:
            Dictionary with study information
        """
        if not dataset:
            return {}
        
        study_info = {}
        
        # Extract common study fields
        study_fields = [
            'StudyInstanceUID',
            'StudyDate',
            'StudyTime',
            'StudyDescription',
            'StudyID',
            'AccessionNumber',
            'ReferringPhysicianName'
        ]
        
        for field in study_fields:
            if field in dataset:
                study_info[field] = str(getattr(dataset, field))
        
        return study_info
    
    def extract_series_info(self, dataset: Dataset) -> Dict[str, Any]:
        """
        Extract series information from DICOM dataset
        
        Args:
            dataset: DICOM dataset
            
        Returns:
            Dictionary with series information
        """
        if not dataset:
            return {}
        
        series_info = {}
        
        # Extract common series fields
        series_fields = [
            'SeriesInstanceUID',
            'SeriesNumber',
            'SeriesDate',
            'SeriesTime',
            'SeriesDescription',
            'Modality',
            'BodyPartExamined',
            'PatientPosition'
        ]
        
        for field in series_fields:
            if field in dataset:
                series_info[field] = str(getattr(dataset, field))
        
        return series_info
    
    def anonymize_dicom(self, dataset: Dataset) -> Dataset:
        """
        Anonymize DICOM dataset by removing sensitive information
        
        Args:
            dataset: DICOM dataset
            
        Returns:
            Anonymized DICOM dataset
        """
        if not dataset:
            return dataset
        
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
            if tag in dataset:
                delattr(dataset, tag)
        
        # Anonymize remaining patient information
        if 'PatientName' in dataset:
            dataset.PatientName = 'Anonymous'
        if 'PatientID' in dataset:
            dataset.PatientID = 'ANON0001'
        
        return dataset
    
    def save_dicom(self, dataset: Dataset, file_path: str) -> bool:
        """
        Save DICOM dataset to file
        
        Args:
            dataset: DICOM dataset
            file_path: Path to save file
            
        Returns:
            True if successful, False otherwise
        """
        if not pydicom or not dataset:
            return False
        
        try:
            pydicom.dcmwrite(file_path, dataset)
            logger.info(f"DICOM file saved: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving DICOM file {file_path}: {e}")
            return False


class HL7Handler:
    """Handler for HL7 protocol integration"""
    
    def __init__(self):
        """Initialize HL7 handler"""
        if not hl7:
            logger.warning("hl7 library not installed, HL7 support disabled")
    
    def parse_hl7_message(self, message_str: str) -> Optional[hl7.Message]:
        """
        Parse HL7 message string
        
        Args:
            message_str: HL7 message string
            
        Returns:
            HL7 message object or None if failed
        """
        if not hl7:
            logger.error("hl7 library not installed")
            return None
        
        try:
            message = hl7.parse(message_str)
            logger.info("HL7 message parsed successfully")
            return message
        except Exception as e:
            logger.error(f"Error parsing HL7 message: {e}")
            return None
    
    def extract_patient_info_from_hl7(
        self, message: hl7.Message
    ) -> Dict[str, Any]:
        """
        Extract patient information from HL7 message
        
        Args:
            message: HL7 message object
            
        Returns:
            Dictionary with patient information
        """
        if not message:
            return {}
        
        patient_info = {}
        
        try:
            # Extract from PID segment (Patient Identification)
            if 'PID' in message:
                pid_segment = message['PID']
                if len(pid_segment) > 5:
                    patient_info['PatientID'] = str(pid_segment[3])
                    patient_info['PatientName'] = str(pid_segment[5])
                    patient_info['PatientBirthDate'] = str(pid_segment[7])
                    patient_info['PatientSex'] = str(pid_segment[8])
                    patient_info['PatientAddress'] = str(pid_segment[11])
                    patient_info['PatientPhone'] = str(pid_segment[13])
        except Exception as e:
            logger.error(f"Error extracting patient info from HL7: {e}")
        
        return patient_info
    
    def extract_observation_info_from_hl7(
        self, message: hl7.Message
    ) -> List[Dict[str, Any]]:
        """
        Extract observation information from HL7 message
        
        Args:
            message: HL7 message object
            
        Returns:
            List of observation dictionaries
        """
        if not message:
            return []
        
        observations = []
        
        try:
            # Extract from OBX segments (Observation Results)
            for obx_segment in message['OBX']:
                if len(obx_segment) > 5:
                    observation = {
                        'ObservationID': str(obx_segment[3]),
                        'ObservationValue': str(obx_segment[5]),
                        'Units': str(obx_segment[6]),
                        'ReferenceRange': str(obx_segment[7]),
                        'AbnormalFlags': str(obx_segment[8]),
                        'ObservationDateTime': str(obx_segment[14])
                    }
                    observations.append(observation)
        except Exception as e:
            logger.error(f"Error extracting observations from HL7: {e}")
        
        return observations
    
    def create_hl7_ack_message(self, original_message: hl7.Message) -> str:
        """
        Create HL7 acknowledgment message
        
        Args:
            original_message: Original HL7 message
            
        Returns:
            HL7 acknowledgment message string
        """
        if not hl7 or not original_message:
            return ""
        
        try:
            # Create ACK message
            ack = hl7.Message()
            ack.msh = original_message.msh
            
            # Set message type to ACK
            ack.msh.message_type = 'ACK'
            
            # Add MSA segment (Message Acknowledgment)
            msa = hl7.Segment('MSA')
            msa[1] = 'AA'  # Accept acknowledgment code
            # Message control ID
            msa[2] = original_message.msh.message_control_id
            ack.msa = msa
            
            return str(ack)
        except Exception as e:
            logger.error(f"Error creating HL7 ACK message: {e}")
            return ""


class MedicalEquipmentInterface:
    """Interface for medical equipment integration"""
    
    def __init__(self):
        """Initialize medical equipment interface"""
        self.dicom_handler = DICOMHandler()
        self.hl7_handler = HL7Handler()
        self.equipment_data_dir = "equipment_data"
        os.makedirs(self.equipment_data_dir, exist_ok=True)
    
    def process_dicom_from_equipment(
        self, file_data: bytes, filename: str
    ) -> Dict[str, Any]:
        """
        Process DICOM data received from medical equipment
        
        Args:
            file_data: DICOM file data
            filename: Original filename
            
        Returns:
            Processing results
        """
        # Validate and sanitize file
        is_valid, sanitized_data, message = validate_and_sanitize_file(
            file_data, filename
        )
        
        if not is_valid:
            return {
                'success': False,
                'error': message
            }
        
        # Save to temporary file
        temp_path = os.path.join(self.equipment_data_dir, f"temp_{filename}")
        try:
            with open(temp_path, 'wb') as f:
                f.write(sanitized_data)
        except Exception as e:
            logger.error(f"Error saving temporary DICOM file: {e}")
            return {
                'success': False,
                'error': f"Error saving file: {e}"
            }
        
        # Load DICOM file
        dataset = self.dicom_handler.load_dicom_file(temp_path)
        if not dataset:
            os.remove(temp_path)
            return {
                'success': False,
                'error': "Failed to load DICOM file"
            }
        
        # Extract information
        patient_info = self.dicom_handler.extract_patient_info(dataset)
        study_info = self.dicom_handler.extract_study_info(dataset)
        series_info = self.dicom_handler.extract_series_info(dataset)
        
        # Anonymize for privacy
        anonymized_dataset = self.dicom_handler.anonymize_dicom(dataset)
        
        # Save anonymized version
        anonymized_path = os.path.join(
            self.equipment_data_dir, 
            f"anonymized_{filename}"
        )
        self.dicom_handler.save_dicom(anonymized_dataset, anonymized_path)
        
        # Clean up temporary file
        os.remove(temp_path)
        
        return {
            'success': True,
            'patient_info': patient_info,
            'study_info': study_info,
            'series_info': series_info,
            'anonymized_file': anonymized_path,
            'message': 'DICOM file processed successfully'
        }
    
    def process_hl7_from_equipment(self, message_str: str) -> Dict[str, Any]:
        """
        Process HL7 message received from medical equipment
        
        Args:
            message_str: HL7 message string
            
        Returns:
            Processing results
        """
        # Parse HL7 message
        message = self.hl7_handler.parse_hl7_message(message_str)
        if not message:
            return {
                'success': False,
                'error': "Failed to parse HL7 message"
            }
        
        # Extract information
        patient_info = self.hl7_handler.extract_patient_info_from_hl7(message)
        observations = (
            self.hl7_handler.extract_observation_info_from_hl7(message)
        )
        
        # Create acknowledgment
        ack_message = self.hl7_handler.create_hl7_ack_message(message)
        
        # Save to file for audit
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        hl7_file_path = os.path.join(
            self.equipment_data_dir, 
            f"hl7_message_{timestamp}.hl7"
        )
        try:
            with open(hl7_file_path, 'w', encoding='utf-8') as f:
                f.write(message_str)
        except Exception as e:
            logger.error(f"Error saving HL7 message: {e}")
        
        return {
            'success': True,
            'patient_info': patient_info,
            'observations': observations,
            'ack_message': ack_message,
            'saved_file': hl7_file_path,
            'message': 'HL7 message processed successfully'
        }
    
    def get_equipment_data_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about equipment data processing
        
        Returns:
            Dictionary with statistics
        """
        try:
            files = os.listdir(self.equipment_data_dir)
            dicom_files = [f for f in files if f.endswith('.dcm')]
            hl7_files = [f for f in files if f.endswith('.hl7')]
            
            return {
                'total_files': len(files),
                'dicom_files': len(dicom_files),
                'hl7_files': len(hl7_files),
                'equipment_data_dir': self.equipment_data_dir
            }
        except Exception as e:
            logger.error(f"Error getting equipment data statistics: {e}")
            return {
                'total_files': 0,
                'dicom_files': 0,
                'hl7_files': 0,
                'error': str(e)
            }


# Global medical equipment interface instance
medical_equipment_interface = MedicalEquipmentInterface()


def process_medical_equipment_data(
    data_type: str,
    data: Any,
    filename: Optional[str] = None
) -> Dict[str, Any]:
    """
    Process data from medical equipment
    
    Args:
        data_type: Type of data ('dicom' or 'hl7')
        data: Data to process (bytes for DICOM, string for HL7)
        filename: Original filename (for DICOM)
        
    Returns:
        Processing results
    """
    if data_type.lower() == 'dicom':
        if isinstance(data, bytes) and filename:
            return medical_equipment_interface.process_dicom_from_equipment(
                data, filename
            )
        else:
            return {
                'success': False,
                'error': "Invalid DICOM data or filename"
            }
    elif data_type.lower() == 'hl7':
        if isinstance(data, str):
            return medical_equipment_interface.process_hl7_from_equipment(data)
        else:
            return {
                'success': False,
                'error': "Invalid HL7 data"
            }
    else:
        return {
            'success': False,
            'error': f"Unsupported data type: {data_type}"
        }