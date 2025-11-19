"""
Medical Records Service for Medical AI System
"""
from typing import Dict, Any
from ..models import Patient, MedicalTest, DiagnosticResult
from ..database import SessionLocal
from ..logging_config import logger
from ..audit import audit_logger


class MedicalRecordsService:
    """Service for handling medical records operations"""
    
    def __init__(self):
        """Initialize medical records service"""
        pass
    
    def create_patient_record(
        self, 
        user_id: int, 
        patient_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a new patient record
        
        Args:
            user_id: ID of the user creating the record
            patient_data: Dictionary with patient information
            
        Returns:
            Dictionary with patient creation result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Create new patient record
            patient = Patient(
                full_name=patient_data.get('full_name'),
                date_of_birth=patient_data.get('date_of_birth'),
                gender=patient_data.get('gender'),
                owner_id=user_id
            )
            
            db.add(patient)
            db.commit()
            db.refresh(patient)
            
            # Log the action
            audit_logger.log_user_action(
                user_id=user_id,
                action="create",
                resource_type="patient",
                resource_id=patient.id,
                details={"patient_name": patient.full_name}
            )
            
            logger.info(f"Patient record created: {patient.full_name}")
            
            return {
                'success': True,
                'patient_id': patient.id,
                'message': 'Patient record created successfully'
            }
            
        except Exception as e:
            logger.error(f"Error creating patient record: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def create_medical_test(
        self, 
        user_id: int, 
        patient_id: int,
        test_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a new medical test record
        
        Args:
            user_id: ID of the user creating the test
            patient_id: ID of the patient
            test_data: Dictionary with test information
            
        Returns:
            Dictionary with test creation result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Verify patient exists and belongs to user (or user has 
            # permission)
            patient_query = db.query(Patient)
            patient = patient_query.filter(
                Patient.id == patient_id
            ).first()
            
            if not patient:
                return {
                    'success': False,
                    'error': 'Patient not found'
                }
            
            # Create new medical test record
            medical_test = MedicalTest(
                test_type=test_data.get('test_type'),
                patient_id=patient_id,
                status=test_data.get('status', 'Pending')
            )
            
            db.add(medical_test)
            db.commit()
            db.refresh(medical_test)
            
            # Log the action
            audit_logger.log_user_action(
                user_id=user_id,
                action="create",
                resource_type="medical_test",
                resource_id=medical_test.id,
                details={
                    "test_type": medical_test.test_type,
                    "patient_id": patient_id
                }
            )
            
            logger.info(
                f"Medical test created: {medical_test.test_type} "
                f"for patient {patient_id}"
            )
            
            return {
                'success': True,
                'test_id': medical_test.id,
                'message': 'Medical test created successfully'
            }
            
        except Exception as e:
            logger.error(f"Error creating medical test: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def add_diagnostic_result(
        self, 
        user_id: int, 
        test_id: int,
        result_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Add diagnostic result to a medical test
        
        Args:
            user_id: ID of the user adding the result
            test_id: ID of the medical test
            result_data: Dictionary with result information
            
        Returns:
            Dictionary with result addition result
        """
        db = None
        try:
            db = SessionLocal()
            
            # Verify test exists
            test_query = db.query(MedicalTest)
            medical_test = test_query.filter(
                MedicalTest.id == test_id
            ).first()
            
            if not medical_test:
                return {
                    'success': False,
                    'error': 'Medical test not found'
                }
            
            # Create new diagnostic result
            diagnostic_result = DiagnosticResult(
                result_summary=result_data.get('result_summary'),
                confidence_score=result_data.get('confidence_score'),
                ai_model_version=result_data.get('ai_model_version'),
                test_id=test_id
            )
            
            db.add(diagnostic_result)
            db.commit()
            db.refresh(diagnostic_result)
            
            # Update test status
            medical_test.status = "Completed"
            db.commit()
            
            # Log the action
            audit_logger.log_user_action(
                user_id=user_id,
                action="create",
                resource_type="diagnostic_result",
                resource_id=diagnostic_result.id,
                details={
                    "test_id": test_id,
                    "confidence_score": diagnostic_result.confidence_score
                }
            )
            
            logger.info(
                f"Diagnostic result added: Test {test_id}, "
                f"Confidence: {diagnostic_result.confidence_score}"
            )
            
            return {
                'success': True,
                'result_id': diagnostic_result.id,
                'message': 'Diagnostic result added successfully'
            }
            
        except Exception as e:
            logger.error(f"Error adding diagnostic result: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def get_patient_records(
        self, 
        user_id: int, 
        patient_id: int
    ) -> Dict[str, Any]:
        """
        Get patient records
        
        Args:
            user_id: ID of the user requesting the records
            patient_id: ID of the patient
            
        Returns:
            Dictionary with patient records
        """
        db = None
        try:
            db = SessionLocal()
            
            # Verify patient exists
            patient_query = db.query(Patient)
            patient = patient_query.filter(
                Patient.id == patient_id
            ).first()
            
            if not patient:
                return {
                    'success': False,
                    'error': 'Patient not found'
                }
            
            # Get medical tests for the patient
            tests_query = db.query(MedicalTest)
            medical_tests = tests_query.filter(
                MedicalTest.patient_id == patient_id
            ).all()
            
            # Format date of birth
            dob = None
            if patient.date_of_birth:
                dob = patient.date_of_birth.isoformat()
            
            # Initialize patient data
            patient_data = {
                'id': patient.id,
                'full_name': patient.full_name,
                'date_of_birth': dob,
                'gender': patient.gender,
                'medical_tests': []
            }
            
            for test in medical_tests:
                # Get diagnostic results for this test
                results_query = db.query(DiagnosticResult)
                results = results_query.filter(
                    DiagnosticResult.test_id == test.id
                ).all()
                
                # Format submission date
                submission_date = None
                if test.submission_date:
                    submission_date = test.submission_date.isoformat()
                
                # Format result dates
                formatted_results = []
                for result in results:
                    result_date = None
                    if result.result_date:
                        result_date = result.result_date.isoformat()
                    
                    formatted_result = {
                        'id': result.id,
                        'result_summary': result.result_summary,
                        'confidence_score': result.confidence_score,
                        'ai_model_version': result.ai_model_version,
                        'result_date': result_date
                    }
                    formatted_results.append(formatted_result)
                
                test_data = {
                    'id': test.id,
                    'test_type': test.test_type,
                    'submission_date': submission_date,
                    'status': test.status,
                    'diagnostic_results': formatted_results
                }
                
                patient_data['medical_tests'].append(test_data)
            
            # Log the action
            audit_logger.log_user_action(
                user_id=user_id,
                action="read",
                resource_type="patient_records",
                resource_id=patient_id
            )
            
            return {
                'success': True,
                'patient': patient_data
            }
            
        except Exception as e:
            logger.error(f"Error getting patient records: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()
    
    def search_medical_tests(
        self, 
        user_id: int, 
        search_criteria: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Search medical tests based on criteria
        
        Args:
            user_id: ID of the user searching
            search_criteria: Dictionary with search parameters
            
        Returns:
            Dictionary with search results
        """
        db = None
        try:
            db = SessionLocal()
            
            # Build query based on search criteria
            query = db.query(MedicalTest)
            
            # Apply filters
            if 'test_type' in search_criteria:
                query = query.filter(
                    MedicalTest.test_type == search_criteria['test_type']
                )
            
            if 'status' in search_criteria:
                query = query.filter(
                    MedicalTest.status == search_criteria['status']
                )
            
            if 'date_from' in search_criteria:
                query = query.filter(
                    MedicalTest.submission_date >= search_criteria['date_from']
                )
            
            if 'date_to' in search_criteria:
                query = query.filter(
                    MedicalTest.submission_date <= search_criteria['date_to']
                )
            
            # Execute query
            medical_tests = query.all()
            
            # Format results
            results = []
            for test in medical_tests:
                # Get patient information
                patient_query = db.query(Patient)
                patient = patient_query.filter(
                    Patient.id == test.patient_id
                ).first()
                
                # Get diagnostic results
                results_query = db.query(DiagnosticResult)
                results_data = results_query.filter(
                    DiagnosticResult.test_id == test.id
                ).all()
                
                # Format submission date
                submission_date = None
                if test.submission_date:
                    submission_date = test.submission_date.isoformat()
                
                test_result = {
                    'id': test.id,
                    'test_type': test.test_type,
                    'submission_date': submission_date,
                    'status': test.status,
                    'patient': {
                        'id': patient.id if patient else None,
                        'full_name': patient.full_name if patient else None
                    },
                    'results_count': len(results_data)
                }
                
                results.append(test_result)
            
            # Log the action
            audit_logger.log_user_action(
                user_id=user_id,
                action="search",
                resource_type="medical_tests",
                details=search_criteria
            )
            
            return {
                'success': True,
                'tests': results,
                'count': len(results)
            }
            
        except Exception as e:
            logger.error(f"Error searching medical tests: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            if db:
                db.close()


# Global medical records service instance
medical_records_service = MedicalRecordsService()