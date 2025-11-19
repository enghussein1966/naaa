"""
AI Orchestrator for workflow management in Medical AI System
"""
from typing import Dict, Any, List, Optional
from enum import Enum
from datetime import datetime
import uuid
import json
from .logging_config import logger
from .audit import audit_logger
from .services.ai_analysis_service import ai_service


class WorkflowStatus(Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowStep:
    """Represents a single step in a workflow"""
    
    def __init__(
        self, 
        name: str, 
        task_type: str, 
        parameters: Dict[str, Any],
        dependencies: List[str] = None
    ):
        """
        Initialize workflow step
        
        Args:
            name: Name of the step
            task_type: Type of task to execute
            parameters: Parameters for the task
            dependencies: List of step names this step depends on
        """
        self.name = name
        self.task_type = task_type
        self.parameters = parameters
        self.dependencies = dependencies or []
        self.status = WorkflowStatus.PENDING
        self.result = None
        self.error = None
        self.start_time = None
        self.end_time = None
        self.job_id = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary representation"""
        return {
            'name': self.name,
            'task_type': self.task_type,
            'parameters': self.parameters,
            'dependencies': self.dependencies,
            'status': self.status.value,
            'result': self.result,
            'error': self.error,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'job_id': self.job_id
        }


class Workflow:
    """Represents a complete workflow"""
    
    def __init__(self, name: str, steps: List[WorkflowStep]):
        """
        Initialize workflow
        
        Args:
            name: Name of the workflow
            steps: List of steps in the workflow
        """
        self.id = str(uuid.uuid4())
        self.name = name
        self.steps = {step.name: step for step in steps}
        self.status = WorkflowStatus.PENDING
        self.created_at = datetime.now()
        self.started_at = None
        self.completed_at = None
        self.user_id = None
        self.metadata = {}
    
    def get_step(self, step_name: str) -> Optional[WorkflowStep]:
        """Get a step by name"""
        return self.steps.get(step_name)
    
    def get_ready_steps(self) -> List[WorkflowStep]:
        """Get steps that are ready to execute (dependencies met)"""
        ready_steps = []
        for step in self.steps.values():
            if step.status == WorkflowStatus.PENDING:
                # Check if all dependencies are completed
                dependencies_met = True
                for dep_name in step.dependencies:
                    dep_step = self.steps.get(dep_name)
                    if not dep_step or dep_step.status != WorkflowStatus.COMPLETED:
                        dependencies_met = False
                        break
                
                if dependencies_met:
                    ready_steps.append(step)
        
        return ready_steps
    
    def update_step_status(
        self, 
        step_name: str, 
        status: WorkflowStatus, 
        result: Any = None, 
        error: str = None
    ):
        """Update the status of a step"""
        step = self.steps.get(step_name)
        if step:
            step.status = status
            step.result = result
            step.error = error
            if status == WorkflowStatus.RUNNING:
                step.start_time = datetime.now()
            elif status in [WorkflowStatus.COMPLETED, WorkflowStatus.FAILED]:
                step.end_time = datetime.now()
    
    def check_completion(self):
        """Check if workflow is completed or failed"""
        all_completed = True
        any_failed = False
        
        for step in self.steps.values():
            if step.status == WorkflowStatus.FAILED:
                any_failed = True
            elif step.status != WorkflowStatus.COMPLETED:
                all_completed = False
        
        if any_failed:
            self.status = WorkflowStatus.FAILED
            self.completed_at = datetime.now()
        elif all_completed:
            self.status = WorkflowStatus.COMPLETED
            self.completed_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert workflow to dictionary representation"""
        return {
            'id': self.id,
            'name': self.name,
            'steps': {name: step.to_dict() for name, step in self.steps.items()},
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': (
                self.completed_at.isoformat() if self.completed_at else None
            ),
            'user_id': self.user_id,
            'metadata': self.metadata
        }


class AIOrchestrator:
    """Orchestrator for managing AI workflows"""
    
    def __init__(self):
        """Initialize AI orchestrator"""
        self.workflows: Dict[str, Workflow] = {}
        self.active_workflows: set = set()
    
    def create_workflow(
        self, 
        name: str, 
        steps: List[Dict[str, Any]], 
        user_id: int = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Create a new workflow
        
        Args:
            name: Name of the workflow
            steps: List of step definitions
            user_id: ID of the user creating the workflow
            metadata: Additional metadata
            
        Returns:
            Workflow ID
        """
        # Convert step definitions to WorkflowStep objects
        workflow_steps = []
        for step_def in steps:
            step = WorkflowStep(
                name=step_def['name'],
                task_type=step_def['task_type'],
                parameters=step_def.get('parameters', {}),
                dependencies=step_def.get('dependencies', [])
            )
            workflow_steps.append(step)
        
        # Create workflow
        workflow = Workflow(name, workflow_steps)
        workflow.user_id = user_id
        workflow.metadata = metadata or {}
        
        # Store workflow
        self.workflows[workflow.id] = workflow
        
        # Log workflow creation
        audit_logger.log_user_action(
            user_id=user_id or 0,
            action="create_workflow",
            resource_type="workflow",
            resource_id=None,
            details={
                'workflow_id': workflow.id,
                'workflow_name': name,
                'steps_count': len(steps)
            }
        )
        
        logger.info(f"Created workflow {workflow.id}: {name}")
        return workflow.id
    
    def start_workflow(self, workflow_id: str) -> bool:
        """
        Start executing a workflow
        
        Args:
            workflow_id: ID of the workflow to start
            
        Returns:
            True if workflow started successfully, False otherwise
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return False
        
        if workflow.status != WorkflowStatus.PENDING:
            logger.error(f"Workflow {workflow_id} is not in PENDING state")
            return False
        
        workflow.status = WorkflowStatus.RUNNING
        workflow.started_at = datetime.now()
        self.active_workflows.add(workflow_id)
        
        # Log workflow start
        audit_logger.log_user_action(
            user_id=workflow.user_id or 0,
            action="start_workflow",
            resource_type="workflow",
            resource_id=None,
            details={
                'workflow_id': workflow_id,
                'workflow_name': workflow.name
            }
        )
        
        logger.info(f"Started workflow {workflow_id}: {workflow.name}")
        return True
    
    def execute_step(self, workflow_id: str, step_name: str) -> bool:
        """
        Execute a single step in a workflow
        
        Args:
            workflow_id: ID of the workflow
            step_name: Name of the step to execute
            
        Returns:
            True if step executed successfully, False otherwise
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return False
        
        step = workflow.get_step(step_name)
        if not step:
            logger.error(f"Step {step_name} not found in workflow {workflow_id}")
            return False
        
        if step.status != WorkflowStatus.PENDING:
            logger.error(f"Step {step_name} is not in PENDING state")
            return False
        
        # Update step status to running
        workflow.update_step_status(step_name, WorkflowStatus.RUNNING)
        
        try:
            # Execute the task based on task type
            result = self._execute_task(step.task_type, step.parameters)
            
            # Update step status to completed
            workflow.update_step_status(
                step_name, 
                WorkflowStatus.COMPLETED, 
                result=result
            )
            
            logger.info(f"Completed step {step_name} in workflow {workflow_id}")
            return True
            
        except Exception as e:
            # Update step status to failed
            workflow.update_step_status(
                step_name, 
                WorkflowStatus.FAILED, 
                error=str(e)
            )
            
            logger.error(
                f"Failed to execute step {step_name} in workflow {workflow_id}: {e}"
            )
            return False
    
    def _execute_task(
        self, 
        task_type: str, 
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a task based on its type
        
        Args:
            task_type: Type of task to execute
            parameters: Parameters for the task
            
        Returns:
            Task execution result
        """
        if task_type == "image_analysis":
            return ai_service.analyze_medical_image(
                image_data=parameters['image_data']
            )
        elif task_type == "basic_analysis":
            return ai_service.analyze_basic_medical_data(
                lab_data=parameters['lab_data'],
                algorithm=parameters.get('algorithm', 'ensemble')
            )
        elif task_type == "anomaly_detection":
            return ai_service.detect_anomalies_in_data(
                lab_values=parameters['lab_values']
            )
        elif task_type == "timeseries_analysis":
            return ai_service.analyze_time_series_data(
                time_data=parameters['time_data']
            )
        elif task_type == "module_analysis":
            return ai_service.analyze_with_module(
                module_name=parameters['module_name'],
                input_data=parameters['input_data'],
                **parameters.get('additional_params', {})
            )
        else:
            raise ValueError(f"Unknown task type: {task_type}")
    
    def get_ready_steps(self, workflow_id: str) -> List[str]:
        """
        Get names of steps that are ready to execute
        
        Args:
            workflow_id: ID of the workflow
            
        Returns:
            List of step names that are ready to execute
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return []
        
        ready_steps = workflow.get_ready_steps()
        return [step.name for step in ready_steps]
    
    def get_workflow_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the status of a workflow
        
        Args:
            workflow_id: ID of the workflow
            
        Returns:
            Workflow status information or None if not found
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return None
        
        return workflow.to_dict()
    
    def get_all_workflows(self, user_id: int = None) -> List[Dict[str, Any]]:
        """
        Get all workflows, optionally filtered by user
        
        Args:
            user_id: ID of the user (optional)
            
        Returns:
            List of workflow information
        """
        workflows = []
        for workflow in self.workflows.values():
            if user_id is None or workflow.user_id == user_id:
                workflows.append(workflow.to_dict())
        return workflows
    
    def cancel_workflow(self, workflow_id: str) -> bool:
        """
        Cancel a workflow
        
        Args:
            workflow_id: ID of the workflow to cancel
            
        Returns:
            True if workflow was cancelled, False otherwise
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return False
        
        workflow.status = WorkflowStatus.CANCELLED
        workflow.completed_at = datetime.now()
        self.active_workflows.discard(workflow_id)
        
        # Cancel all pending steps
        for step in workflow.steps.values():
            if step.status == WorkflowStatus.PENDING:
                step.status = WorkflowStatus.CANCELLED
        
        # Log workflow cancellation
        audit_logger.log_user_action(
            user_id=workflow.user_id or 0,
            action="cancel_workflow",
            resource_type="workflow",
            resource_id=None,
            details={
                'workflow_id': workflow_id,
                'workflow_name': workflow.name
            }
        )
        
        logger.info(f"Cancelled workflow {workflow_id}: {workflow.name}")
        return True


# Global AI orchestrator instance
ai_orchestrator = AIOrchestrator()


def create_medical_analysis_workflow(
    patient_data: Dict[str, Any],
    user_id: int = None
) -> str:
    """
    Create a standard medical analysis workflow
    
    Args:
        patient_data: Patient data for analysis
        user_id: ID of the user creating the workflow
        
    Returns:
        Workflow ID
    """
    # Define workflow steps
    steps = [
        {
            'name': 'image_analysis',
            'task_type': 'image_analysis',
            'parameters': {
                'image_data': patient_data.get('image_data', '')
            },
            'dependencies': []
        },
        {
            'name': 'result_extraction',
            'task_type': 'basic_analysis',
            'parameters': {
                'lab_data': patient_data.get('lab_data', {}),
                'algorithm': 'ensemble'
            },
            'dependencies': ['image_analysis']
        },
        {
            'name': 'patient_matching',
            'task_type': 'module_analysis',
            'parameters': {
                'module_name': 'patient_matcher',
                'input_data': {
                    'patient_id': patient_data.get('patient_id'),
                    'analysis_results': '{{result_extraction.result}}'
                }
            },
            'dependencies': ['result_extraction']
        },
        {
            'name': 'report_generation',
            'task_type': 'module_analysis',
            'parameters': {
                'module_name': 'report_generator',
                'input_data': {
                    'patient_data': patient_data,
                    'analysis_results': '{{patient_matching.result}}'
                }
            },
            'dependencies': ['patient_matching']
        }
    ]
    
    # Create workflow
    workflow_id = ai_orchestrator.create_workflow(
        name="Medical Analysis Workflow",
        steps=steps,
        user_id=user_id,
        metadata={
            'patient_id': patient_data.get('patient_id'),
            'created_by': 'system',
            'workflow_type': 'medical_analysis'
        }
    )
    
    return workflow_id