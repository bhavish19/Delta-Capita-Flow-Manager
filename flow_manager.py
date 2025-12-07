"""
Flow Manager Core Implementation
"""

from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
END_FLOW = "end"
DEFAULT_FLOW_ID = "unknown"
DEFAULT_FLOW_NAME = "Unnamed Flow"


class TaskStatus(Enum):
    """Status of a task execution"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    SKIPPED = "skipped"


class FlowStatus(Enum):
    """Status of the entire flow"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TERMINATED = "terminated"


# Custom Exceptions
class FlowValidationError(ValueError):
    """Raised when flow validation fails"""
    pass


class TaskNotFoundError(ValueError):
    """Raised when a task is not found"""
    pass


class Task:
    """
    Represents a task in the flow.
    
    A task is a unit of work that can be executed. Each task has:
    - A name identifier
    - A description
    - An execution function
    - A status after execution
    - A result (data returned from execution)
    """
    
    def __init__(self, name: str, description: str, execute_func: Optional[Callable[[Dict[str, Any]], Any]] = None):
        self.name = name
        self.description = description
        self.execute_func = execute_func
        self.status = TaskStatus.PENDING
        self.result: Optional[Any] = None
        self.error: Optional[str] = None
    
    def execute(self, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Execute the task.
        
        Args:
            context: Shared context dictionary passed between tasks
            
        Returns:
            bool: True if task succeeded, False otherwise
        """
        if context is None:
            context = {}
        
        self.status = TaskStatus.RUNNING
        logger.info(f"Executing task: {self.name} - {self.description}")
        
        try:
            if self.execute_func:
                self.result = self.execute_func(context)
                # Task succeeds if no exception is raised
                # If result is False, we consider it a failure
                if self.result is False:
                    self.status = TaskStatus.FAILURE
                    self.error = "Task returned False"
                    return False
                self.status = TaskStatus.SUCCESS
                logger.info(f"Task {self.name} completed successfully")
                return True
            else:
                # If no execute function is provided, task succeeds by default
                self.status = TaskStatus.SUCCESS
                self.result = {"message": "Task executed (no function provided)"}
                logger.info(f"Task {self.name} completed (no function provided)")
                return True
        except Exception as e:
            self.status = TaskStatus.FAILURE
            self.error = str(e)
            logger.error(f"Task {self.name} failed: {str(e)}")
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary representation"""
        return {
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "result": self.result,
            "error": self.error
        }


class Condition:
    """
    Represents a condition that evaluates task results.
    
    A condition determines the next step based on the outcome of a source task:
    - If outcome is "success" and task succeeded -> go to target_task_success
    - If outcome is "success" and task failed -> go to target_task_failure
    - If outcome is "failure" and task failed -> go to target_task_success
    - If outcome is "failure" and task succeeded -> go to target_task_failure
    """
    
    def __init__(self, name: str, description: str, source_task: str, 
                 outcome: str, target_task_success: str, target_task_failure: str):
        self.name = name
        self.description = description
        self.source_task = source_task
        self.outcome = outcome  # "success" or "failure"
        self.target_task_success = target_task_success
        self.target_task_failure = target_task_failure
    
    def evaluate(self, task_status: TaskStatus) -> str:
        """
        Evaluate the condition based on task status.
        
        Args:
            task_status: The status of the source task
            
        Returns:
            str: The name of the next task to execute, or "end" to terminate
        """
        # If outcome is "success", we check if task succeeded
        if self.outcome == "success":
            return self.target_task_success if task_status == TaskStatus.SUCCESS else self.target_task_failure
        # If outcome is "failure", we check if task failed
        elif self.outcome == "failure":
            return self.target_task_success if task_status == TaskStatus.FAILURE else self.target_task_failure
        else:
            logger.warning(f"Unknown outcome type: {self.outcome}")
            return self.target_task_failure
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert condition to dictionary representation"""
        return {
            "name": self.name,
            "description": self.description,
            "source_task": self.source_task,
            "outcome": self.outcome,
            "target_task_success": self.target_task_success,
            "target_task_failure": self.target_task_failure
        }


class FlowManager:
    """
    Main Flow Manager class that orchestrates task execution.
    
    The FlowManager:
    1. Loads flow definitions from JSON
    2. Executes tasks sequentially
    3. Evaluates conditions after each task
    4. Determines the next task or ends the flow
    """
    
    def __init__(self, flow_definition: Dict[str, Any]):
        """
        Initialize the FlowManager with a flow definition.
        
        Args:
            flow_definition: Dictionary containing flow configuration
        """
        self.flow_id = flow_definition.get("id", DEFAULT_FLOW_ID)
        self.flow_name = flow_definition.get("name", DEFAULT_FLOW_NAME)
        self.start_task = flow_definition.get("start_task")
        self.tasks: Dict[str, Task] = {}
        self.conditions: Dict[str, Condition] = {}
        self.status = FlowStatus.PENDING
        self.context: Dict[str, Any] = {}  # Shared context between tasks
        self.execution_log: List[Dict[str, Any]] = []
        
        # Load tasks
        for task_def in flow_definition.get("tasks", []):
            task = Task(
                name=task_def["name"],
                description=task_def.get("description", "")
            )
            self.tasks[task.name] = task
        
        # Load conditions
        for condition_def in flow_definition.get("conditions", []):
            condition = Condition(
                name=condition_def["name"],
                description=condition_def.get("description", ""),
                source_task=condition_def["source_task"],
                outcome=condition_def["outcome"],
                target_task_success=condition_def["target_task_success"],
                target_task_failure=condition_def["target_task_failure"]
            )
            self.conditions[condition.source_task] = condition
        
        # Validate flow
        self._validate_flow()
    
    def _validate_flow(self):
        """Validate that the flow definition is correct"""
        if not self.start_task:
            raise FlowValidationError("Flow must have a start_task")
        
        if self.start_task not in self.tasks:
            raise FlowValidationError(f"Start task '{self.start_task}' not found in tasks")
        
        # Check that all conditions reference valid tasks
        for condition in self.conditions.values():
            self._validate_condition(condition)
    
    def _validate_condition(self, condition: 'Condition'):
        """Validate a single condition"""
        if condition.source_task not in self.tasks:
            raise FlowValidationError(
                f"Condition '{condition.name}' references unknown task '{condition.source_task}'"
            )
        if condition.target_task_success != END_FLOW and condition.target_task_success not in self.tasks:
            raise FlowValidationError(
                f"Condition '{condition.name}' references unknown task '{condition.target_task_success}'"
            )
        if condition.target_task_failure != END_FLOW and condition.target_task_failure not in self.tasks:
            raise FlowValidationError(
                f"Condition '{condition.name}' references unknown task '{condition.target_task_failure}'"
            )
    
    def register_task_function(self, task_name: str, execute_func: Callable[[Dict[str, Any]], Any]):
        """
        Register an execution function for a task.
        
        Args:
            task_name: Name of the task
            execute_func: Function to execute for this task
            
        Raises:
            TaskNotFoundError: If task is not found in flow
        """
        if task_name not in self.tasks:
            raise TaskNotFoundError(f"Task '{task_name}' not found in flow")
        self.tasks[task_name].execute_func = execute_func
    
    def execute(self) -> Dict[str, Any]:
        """
        Execute the flow.
        
        Returns:
            Dictionary containing execution results and status
        """
        self.status = FlowStatus.RUNNING
        logger.info(f"Starting flow execution: {self.flow_name} (ID: {self.flow_id})")
        
        current_task_name = self.start_task
        
        while current_task_name and current_task_name != END_FLOW:
            if not self._task_exists(current_task_name):
                break
            
            task = self.tasks[current_task_name]
            success = self._execute_task(task)
            current_task_name = self._determine_next_task(task, success)
            self._update_flow_status(success, current_task_name)
        
        logger.info(f"Flow execution completed with status: {self.status.value}")
        return self._build_execution_result()
    
    def _task_exists(self, task_name: str) -> bool:
        """Check if task exists, log error and update status if not"""
        if task_name not in self.tasks:
            logger.error(f"Task '{task_name}' not found")
            self.status = FlowStatus.FAILED
            return False
        return True
    
    def _execute_task(self, task: 'Task') -> bool:
        """Execute a task and log the result"""
        success = task.execute(self.context)
        execution_entry = {
            "task": task.name,
            "status": task.status.value,
            "result": task.result,
            "error": task.error
        }
        self.execution_log.append(execution_entry)
        return success
    
    def _determine_next_task(self, task: 'Task', success: bool) -> str:
        """Determine the next task based on conditions"""
        if task.name in self.conditions:
            condition = self.conditions[task.name]
            next_task = condition.evaluate(task.status)
            logger.info(f"Condition '{condition.name}' evaluated: next task = {next_task}")
            return next_task
        else:
            logger.info(f"No condition defined for task '{task.name}', ending flow")
            return END_FLOW
    
    def _update_flow_status(self, success: bool, next_task: str):
        """Update flow status based on task result and next task"""
        if next_task == END_FLOW:
            self.status = FlowStatus.COMPLETED if success else FlowStatus.FAILED
    
    def _build_execution_result(self) -> Dict[str, Any]:
        """Build the execution result dictionary"""
        return {
            "flow_id": self.flow_id,
            "flow_name": self.flow_name,
            "status": self.status.value,
            "execution_log": self.execution_log,
            "context": self.context
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the flow"""
        return {
            "flow_id": self.flow_id,
            "flow_name": self.flow_name,
            "status": self.status.value,
            "tasks": {name: task.to_dict() for name, task in self.tasks.items()},
            "execution_log": self.execution_log
        }
    
    @staticmethod
    def from_json(json_str: str) -> 'FlowManager':
        """
        Create a FlowManager from a JSON string.
        
        Args:
            json_str: JSON string containing flow definition
            
        Returns:
            FlowManager instance
        """
        flow_data = json.loads(json_str)
        return FlowManager(flow_data.get("flow", flow_data))
    
    @staticmethod
    def from_file(file_path: str) -> 'FlowManager':
        """
        Create a FlowManager from a JSON file.
        
        Args:
            file_path: Path to JSON file containing flow definition
            
        Returns:
            FlowManager instance
        """
        with open(file_path, 'r') as f:
            flow_data = json.load(f)
        return FlowManager(flow_data.get("flow", flow_data))

