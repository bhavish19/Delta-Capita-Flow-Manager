"""
FastAPI Microservice for Flow Manager
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any
import logging
from flow_manager import FlowManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Flow Manager API",
    description="Microservice for managing and executing task flows",
    version="1.0.0"
)

# In-memory storage for flows (in production, use a database)
flows_storage: Dict[str, FlowManager] = {}


def get_flow(flow_id: str) -> FlowManager:
    """
    Dependency to get a flow by ID.
    
    Raises:
        HTTPException: If flow is not found
    """
    if flow_id not in flows_storage:
        raise HTTPException(status_code=404, detail=f"Flow '{flow_id}' not found")
    return flows_storage[flow_id]


class FlowDefinition(BaseModel):
    """Request model for flow definition"""
    flow: Dict[str, Any]


class TaskFunctionRegistration(BaseModel):
    """Request model for registering task functions"""
    task_name: str
    function_type: str  # "fetch", "process", "store", etc.
    # In a real implementation, there is a need to pass actual functions
    # This is a simplified version


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Flow Manager API",
        "version": "1.0.0",
        "endpoints": {
            "POST /flows": "Create and register a new flow",
            "GET /flows/{flow_id}": "Get flow status",
            "POST /flows/{flow_id}/execute": "Execute a flow",
            "GET /flows": "List all flows"
        }
    }


@app.post("/flows", status_code=201)
async def create_flow(flow_def: FlowDefinition):
    """
    Create and register a new flow.
    
    Args:
        flow_def: Flow definition in JSON format
        
    Returns:
        Created flow information
    """
    try:
        flow_manager = FlowManager(flow_def.flow)
        flows_storage[flow_manager.flow_id] = flow_manager
        
        logger.info(f"Flow created: {flow_manager.flow_id}")
        
        return {
            "message": "Flow created successfully",
            "flow_id": flow_manager.flow_id,
            "flow_name": flow_manager.flow_name,
            "tasks": [task.to_dict() for task in flow_manager.tasks.values()],
            "conditions": [cond.to_dict() for cond in flow_manager.conditions.values()]
        }
    except Exception as e:
        logger.error(f"Error creating flow: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error creating flow: {str(e)}")


@app.get("/flows")
async def list_flows():
    """
    List all registered flows.
    
    Returns:
        List of all flows with their status
    """
    return {
        "flows": [
            {
                "flow_id": flow_id,
                "flow_name": flow.flow_name,
                "status": flow.status.value,
                "num_tasks": len(flow.tasks),
                "num_conditions": len(flow.conditions)
            }
            for flow_id, flow in flows_storage.items()
        ]
    }


@app.get("/flows/{flow_id}")
async def get_flow_status(flow: FlowManager = Depends(get_flow)):
    """
    Get the status of a specific flow.
    
    Args:
        flow: Flow manager instance (injected via dependency)
        
    Returns:
        Flow status and execution details
    """
    return flow.get_status()


@app.post("/flows/{flow_id}/execute")
async def execute_flow(flow: FlowManager = Depends(get_flow)):
    """
    Execute a flow.
    
    Args:
        flow: Flow manager instance (injected via dependency)
        
    Returns:
        Execution results
    """
    try:
        result = flow.execute()
        logger.info(f"Flow {flow.flow_id} executed with status: {result['status']}")
        return result
    except Exception as e:
        logger.error(f"Error executing flow {flow.flow_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error executing flow: {str(e)}")


@app.post("/flows/{flow_id}/register-task")
async def register_task_function(registration: TaskFunctionRegistration, flow: FlowManager = Depends(get_flow)):
    """
    Register an execution function for a task in a flow.
    
    Args:
        registration: Task function registration details
        flow: Flow manager instance (injected via dependency)
    """
    # In a real implementation, there is a need to map function_type to actual functions
    # For now, we'll just acknowledge the registration
    if registration.task_name not in flow.tasks:
        raise HTTPException(
            status_code=404, 
            detail=f"Task '{registration.task_name}' not found in flow"
        )
    
    return {
        "message": f"Task function registration acknowledged for '{registration.task_name}'",
        "note": "In production, actual function registration would occur here"
    }


@app.delete("/flows/{flow_id}")
async def delete_flow(flow: FlowManager = Depends(get_flow)):
    """
    Delete a flow.
    
    Args:
        flow: Flow manager instance (injected via dependency)
    """
    flow_id = flow.flow_id
    del flows_storage[flow_id]
    return {"message": f"Flow '{flow_id}' deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

