# 🔄 Flow Manager System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-Technical%20Assessment-lightgrey.svg)]()

A robust Python-based flow manager system that executes tasks sequentially with conditional logic to determine the next step based on task success or failure. Implemented as a microservice with a clear REST API.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Expected Deliverables](#-expected-deliverables)
  - [1. Flow Design Explanation](#1-flow-design-explanation)
  - [2. Code Implementation](#2-code-implementation)
- [Quick Start](#-quick-start)
- [Architecture](#-architecture)
- [API Documentation](#-api-documentation)
- [Usage Examples](#-usage-examples)
- [Flow Definition](#-flow-definition)
- [Features](#-features)
- [Project Structure](#-project-structure)

---

## 🎯 Overview

The Flow Manager is a microservice that allows you to define workflows consisting of tasks and conditions. Tasks are executed sequentially, and after each task, conditions are evaluated to determine whether to proceed to the next task or end the flow.

### Key Capabilities

- ✅ **Sequential Task Execution** - Execute tasks one after another
- ✅ **Conditional Routing** - Route based on task success/failure
- ✅ **Shared Context** - Pass data between tasks
- ✅ **RESTful API** - Microservice architecture with FastAPI
- ✅ **Generic Design** - Supports any number of tasks and conditions

---

## 📦 Expected Deliverables

This section addresses the requirements specified in the project brief.

### 1. Flow Design Explanation

#### 🔗 How Tasks Depend on One Another

Tasks in the flow are connected through **conditions**. Each condition:

- References a **source task** (the task that was just executed)
- Evaluates the **outcome** of that task (success or failure)
- Determines the **next task** based on the evaluation:
  - ✅ If the outcome matches the condition → proceed to `target_task_success`
  - ❌ If the outcome doesn't match → proceed to `target_task_failure`

**Flow Execution Pattern:**
```
start_task → [Execute Task] → [Evaluate Condition] → [Next Task or End]
```

The flow starts with a `start_task` and follows the chain of conditions until either:
- All tasks complete successfully
- A task fails and the condition routes to `"end"`
- No condition is defined for a task (flow ends automatically)

#### ✅ How Task Success/Failure is Evaluated

Task success/failure is determined by three mechanisms:

1. **Exception Handling** 🚨
   - If a task function raises an exception → task is marked as `FAILURE`

2. **Return Value** 📤
   - If a task function returns `False` → task is marked as `FAILURE`
   - Any other return value (including `None`) → task is marked as `SUCCESS`

3. **Default Success** ✅
   - If a task completes without exceptions and doesn't return `False` → marked as `SUCCESS`

**Task Status Enum:**
| Status | Description |
|--------|-------------|
| `PENDING` | Task hasn't been executed yet |
| `RUNNING` | Task is currently executing |
| `SUCCESS` | Task completed successfully |
| `FAILURE` | Task failed |
| `SKIPPED` | Task was skipped (reserved for future use) |

#### 🔄 What Happens When a Task Fails or Succeeds

**When a Task Succeeds:**
1. Task status is set to `SUCCESS`
2. Task result is stored in the task object
3. The condition for that task is evaluated
4. If condition's `outcome` is `"success"` → flow proceeds to `target_task_success`
5. If condition's `outcome` is `"failure"` → flow proceeds to `target_task_failure`

**When a Task Fails:**
1. Task status is set to `FAILURE`
2. Error message is stored in the task object
3. The condition for that task is evaluated
4. If condition's `outcome` is `"failure"` → flow proceeds to `target_task_success`
5. If condition's `outcome` is `"success"` → flow proceeds to `target_task_failure` (typically `"end"`)

**Flow Termination:**
- If a condition routes to `"end"` → flow stops
- If flow completes all tasks successfully → status is `COMPLETED`
- If a task fails and routes to `"end"` → status is `FAILED`
- If flow is manually terminated → status is `TERMINATED`

### 2. Code Implementation

The implementation includes:

- ✅ **Task Definition** - Each task is defined as a function or class
- ✅ **Flow Logic** - Conditions check for task success/failure
- ✅ **Sequential Execution** - Tasks proceed sequentially or end based on conditions
- ✅ **Error Handling** - Comprehensive exception handling
- ✅ **API Interface** - RESTful microservice with FastAPI

**Core Classes:**
- `FlowManager` - Main orchestrator class
- `Task` - Represents individual tasks
- `Condition` - Defines routing logic

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository** (or download the project files)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Demo

Execute the example flow:
```bash
python main.py
```

### Running the API Server

Start the FastAPI microservice:
```bash
python api.py
```

Or using uvicorn directly:
```bash
uvicorn api:app --reload
```

**Access Points:**
- 🌐 API Base URL: `http://localhost:8000`
- 📚 API Documentation (Swagger UI): `http://localhost:8000/docs`
- 📖 Alternative Docs (ReDoc): `http://localhost:8000/redoc`

---

## 🏗️ Architecture

### Core Components

#### 1. **FlowManager** 🎯
Main orchestrator class that:
- Loads flow definitions from JSON
- Manages task execution
- Evaluates conditions
- Maintains execution context
- Tracks execution logs

#### 2. **Task** ⚙️
Represents a unit of work:
- Has a name, description, and execution function
- Tracks status and results
- Executes and returns success/failure
- Stores errors for debugging

#### 3. **Condition** 🔀
Defines routing logic:
- Links source tasks to target tasks
- Evaluates task outcomes
- Determines next step in flow
- Supports success/failure routing

### System Flow

```
┌─────────────┐
│ FlowManager │
└──────┬──────┘
       │
       ├─── Load Flow Definition (JSON)
       │
       ├─── Register Task Functions
       │
       ├─── Execute Flow
       │    │
       │    ├─── Execute Task
       │    │    │
       │    │    ├─── Success → Evaluate Condition → Next Task
       │    │    │
       │    │    └─── Failure → Evaluate Condition → Next Task or End
       │    │
       │    └─── Continue until "end" or no condition
       │
       └─── Return Execution Results
```

---

## 📡 API Documentation

The microservice exposes the following REST endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API information and available endpoints |
| `POST` | `/flows` | Create and register a new flow |
| `GET` | `/flows` | List all registered flows |
| `GET` | `/flows/{flow_id}` | Get status of a specific flow |
| `POST` | `/flows/{flow_id}/execute` | Execute a flow |
| `POST` | `/flows/{flow_id}/register-task` | Register task functions (simplified) |
| `DELETE` | `/flows/{flow_id}` | Delete a flow |

### Example API Usage

**1. Create a flow:**
```bash
curl -X POST "http://localhost:8000/flows" \
  -H "Content-Type: application/json" \
  -d @sample_flow.json
```

**2. Execute the flow:**
```bash
curl -X POST "http://localhost:8000/flows/flow123/execute"
```

**3. Check flow status:**
```bash
curl "http://localhost:8000/flows/flow123"
```

---

## 💡 Usage Examples

### Example 1: Programmatic Usage

```python
from flow_manager import FlowManager
from example_tasks import fetch_data_task, process_data_task, store_data_task

# Load flow from JSON
flow_manager = FlowManager.from_json(sample_flow_json)

# Register task functions
flow_manager.register_task_function("task1", fetch_data_task)
flow_manager.register_task_function("task2", process_data_task)
flow_manager.register_task_function("task3", store_data_task)

# Execute flow
result = flow_manager.execute()
print(result)
```

### Example 2: Loading from File

```python
from flow_manager import FlowManager

# Load flow from JSON file
flow_manager = FlowManager.from_file("sample_flow.json")

# Register and execute
flow_manager.register_task_function("task1", fetch_data_task)
result = flow_manager.execute()
```

### Example 3: Custom Task Implementation

```python
def my_custom_task(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Custom task that processes data.
    
    Args:
        context: Shared context dictionary
        
    Returns:
        Result dictionary
    """
    # Access previous task results
    previous_data = context.get("previous_task_result")
    
    # Perform custom logic
    result = {
        "processed": True,
        "data": previous_data
    }
    
    # Store in context for next task
    context["my_task_result"] = result
    
    return result
```

---

## 📝 Flow Definition

The flow is defined in JSON format. Here's the structure:

```json
{
    "flow": {
        "id": "flow123",
        "name": "Data processing flow",
        "start_task": "task1",
        "tasks": [
            {
                "name": "task1",
                "description": "Fetch data"
            },
            {
                "name": "task2",
                "description": "Process data"
            },
            {
                "name": "task3",
                "description": "Store data"
            }
        ],
        "conditions": [
            {
                "name": "condition_task1_result",
                "description": "Evaluate the result of task1. If successful, proceed to task2; otherwise, end the flow.",
                "source_task": "task1",
                "outcome": "success",
                "target_task_success": "task2",
                "target_task_failure": "end"
            },
            {
                "name": "condition_task2_result",
                "description": "Evaluate the result of task2. If successful, proceed to task3; otherwise, end the flow.",
                "source_task": "task2",
                "outcome": "success",
                "target_task_success": "task3",
                "target_task_failure": "end"
            }
        ]
    }
}
```

### Flow Definition Fields

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `id` | string | Unique identifier for the flow | ✅ |
| `name` | string | Human-readable flow name | ✅ |
| `start_task` | string | Name of the first task to execute | ✅ |
| `tasks` | array | List of task definitions | ✅ |
| `conditions` | array | List of condition definitions | ✅ |

### Task Definition Fields

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `name` | string | Unique task identifier | ✅ |
| `description` | string | Human-readable task description | ❌ |

### Condition Definition Fields

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `name` | string | Unique condition identifier | ✅ |
| `description` | string | Human-readable condition description | ❌ |
| `source_task` | string | Task that triggers this condition | ✅ |
| `outcome` | string | Expected outcome: `"success"` or `"failure"` | ✅ |
| `target_task_success` | string | Next task if condition matches | ✅ |
| `target_task_failure` | string | Next task if condition doesn't match | ✅ |

### Task Function Signature

Task functions should follow this signature:

```python
from typing import Dict, Any

def my_task(context: Dict[str, Any]) -> Any:
    """
    Custom task implementation.
    
    Args:
        context: Shared context dictionary passed between tasks
        
    Returns:
        Any value. Return False to indicate failure.
        Raise exception to indicate failure.
    """
    # Task logic here
    result = {"status": "success"}
    
    # Store in context for other tasks
    context["my_result"] = result
    
    return result
```

**Important Notes:**
- Return `False` to explicitly indicate task failure
- Raise an exception to indicate task failure
- Any other return value (including `None`) indicates success
- Use `context` to share data between tasks

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔄 **Sequential Execution** | Tasks execute one after another in order |
| 🔀 **Conditional Routing** | Route to next task based on success/failure |
| 📦 **Shared Context** | Pass data between tasks via context dictionary |
| 🛡️ **Error Handling** | Comprehensive exception handling and logging |
| 🌐 **RESTful API** | Microservice architecture with FastAPI |
| ✅ **Flow Validation** | Validates flow definitions before execution |
| 📊 **Execution Logging** | Detailed logs of task execution and results |
| 🔧 **Generic Design** | Supports any number of tasks and conditions |
| 🎯 **Type Safety** | Improved type hints for better IDE support |
| 🧪 **Testable** | Modular design for easy unit testing |

---

## 📁 Project Structure

```
.
├── flow_manager.py      # Core flow manager implementation
├── api.py               # FastAPI microservice endpoints
├── example_tasks.py     # Example task implementations
├── main.py              # Demo script
├── test_flow.py         # Test suite
├── sample_flow.json     # Sample flow definition
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

### File Descriptions

- **`flow_manager.py`** - Core implementation with `FlowManager`, `Task`, and `Condition` classes
- **`api.py`** - FastAPI application with REST endpoints
- **`example_tasks.py`** - Example task functions (fetch, process, store)
- **`main.py`** - Demonstration script showing flow execution
- **`test_flow.py`** - Test suite with success and failure scenarios
- **`sample_flow.json`** - Sample flow definition matching requirements

---

## 🧪 Testing

Run the test suite to verify functionality:

```bash
python test_flow.py
```

The test suite includes:
- ✅ Successful flow execution
- ❌ Failed flow execution (task failure scenario)
- 📁 Flow loading from JSON file

---

## 🔮 Future Enhancements

- [ ] Parallel task execution
- [ ] Retry mechanisms with configurable attempts
- [ ] Timeout handling for long-running tasks
- [ ] Task scheduling (cron-like functionality)
- [ ] Database persistence for flows and execution history
- [ ] Web UI for flow visualization and management
- [ ] More complex condition logic (AND/OR conditions)
- [ ] Task dependencies graph visualization
- [ ] Flow versioning
- [ ] Metrics and monitoring integration

---

## 📄 License

This project is part of a technical assessment.

---

## 👤 Author

Developed as part of the Delta Capita Python Backend Task - Flow Manager Design.

---

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- Python community for best practices and patterns

---

**Made with ❤️ using Python and FastAPI**
