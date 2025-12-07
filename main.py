"""
Main entry point for the Flow Manager system.

This script demonstrates how to use the flow manager with example tasks.
"""

import json
from flow_manager import FlowManager
from example_tasks import fetch_data_task, process_data_task, store_data_task

# Sample flow definition (from requirements)
sample_flow_json = """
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
"""


def main():
    """Main function to demonstrate flow execution"""
    print("=" * 60)
    print("Flow Manager Demo")
    print("=" * 60)
    
    # Create flow manager from JSON
    flow_manager = FlowManager.from_json(sample_flow_json)
    
    # Register task functions
    flow_manager.register_task_function("task1", fetch_data_task)
    flow_manager.register_task_function("task2", process_data_task)
    flow_manager.register_task_function("task3", store_data_task)
    
    print(f"\nFlow: {flow_manager.flow_name} (ID: {flow_manager.flow_id})")
    print(f"Start Task: {flow_manager.start_task}")
    print(f"Tasks: {list(flow_manager.tasks.keys())}")
    print(f"Conditions: {len(flow_manager.conditions)}")
    
    print("\n" + "=" * 60)
    print("Executing Flow...")
    print("=" * 60 + "\n")
    
    # Execute the flow
    result = flow_manager.execute()
    
    print("\n" + "=" * 60)
    print("Execution Results")
    print("=" * 60)
    print(f"Status: {result['status']}")
    print(f"\nExecution Log:")
    for i, entry in enumerate(result['execution_log'], 1):
        print(f"\n  Step {i}: {entry['task']}")
        print(f"    Status: {entry['status']}")
        if entry.get('error'):
            print(f"    Error: {entry['error']}")
        else:
            print(f"    Result: {entry.get('result', 'N/A')}")
    
    print(f"\nFinal Context: {json.dumps(result['context'], indent=2, default=str)}")
    
    return result


if __name__ == "__main__":
    main()

