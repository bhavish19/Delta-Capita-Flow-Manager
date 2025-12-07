"""
Example Task Implementations
"""

from typing import Dict, Any, Optional
from functools import wraps
import time
import random


def ensure_context(func):
    """Decorator to ensure context is not None"""
    @wraps(func)
    def wrapper(context: Optional[Dict[str, Any]] = None, *args, **kwargs):
        if context is None:
            context = {}
        return func(context, *args, **kwargs)
    return wrapper


@ensure_context
def fetch_data_task(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Example task: Fetch data from a source.
    
    Args:
        context: Shared context dictionary
        
    Returns:
        Dictionary containing fetched data
    """
    print("Fetching data...")
    time.sleep(0.5)  # Simulate network delay
    
    # Simulate fetching data
    data = {
        "id": 12345,
        "name": "Sample Data",
        "value": random.randint(1, 100),
        "timestamp": time.time()
    }
    
    # Store in context for other tasks
    context["fetched_data"] = data
    
    print(f"Data fetched successfully: {data}")
    return data


@ensure_context
def process_data_task(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Example task: Process the fetched data.
    
    Args:
        context: Shared context dictionary
        
    Returns:
        Dictionary containing processed data
    """
    if "fetched_data" not in context:
        raise ValueError("No data to process. Fetch data first.")
    
    print("Processing data...")
    time.sleep(0.5)  # Simulate processing time
    
    fetched_data = context["fetched_data"]
    
    # Process the data
    processed_data = {
        "id": fetched_data["id"],
        "name": fetched_data["name"].upper(),
        "value": fetched_data["value"] * 2,
        "processed": True,
        "timestamp": time.time()
    }
    
    # Store in context
    context["processed_data"] = processed_data
    
    print(f"Data processed successfully: {processed_data}")
    return processed_data


@ensure_context
def store_data_task(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Example task: Store the processed data.
    
    Args:
        context: Shared context dictionary
        
    Returns:
        Dictionary containing storage confirmation
    """
    if "processed_data" not in context:
        raise ValueError("No processed data to store. Process data first.")
    
    print("Storing data...")
    time.sleep(0.5)  # Simulate storage delay
    
    processed_data = context["processed_data"]
    
    # Simulate storing data
    storage_result = {
        "stored": True,
        "data_id": processed_data["id"],
        "storage_location": f"/data/{processed_data['id']}.json",
        "timestamp": time.time()
    }
    
    context["storage_result"] = storage_result
    
    print(f"Data stored successfully: {storage_result}")
    return storage_result


@ensure_context
def failing_task(context: Dict[str, Any]) -> bool:
    """
    Example task that always fails (for testing).
    
    Args:
        context: Shared context dictionary
        
    Returns:
        False to indicate failure
    """
    print("This task is designed to fail...")
    time.sleep(0.2)
    return False  # Explicitly return False to indicate failure


@ensure_context
def conditional_task(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Example task that may succeed or fail based on context.
    
    Args:
        context: Shared context dictionary
        
    Returns:
        Result dictionary or raises exception on failure
    """
    # Check if we should succeed or fail
    should_succeed = context.get("should_succeed", True)
    
    if not should_succeed:
        raise Exception("Task failed due to context condition")
    
    return {"status": "success", "message": "Task completed successfully"}

