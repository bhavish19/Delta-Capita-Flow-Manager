"""
Test script to demonstrate different flow scenarios including failure cases.
"""

from flow_manager import FlowManager
from example_tasks import fetch_data_task, process_data_task, store_data_task, failing_task

# Test flow with failure scenario
test_flow_json = """
{
    "flow": {
        "id": "test_flow",
        "name": "Test flow with failure",
        "start_task": "task1",
        "tasks": [
            {
                "name": "task1",
                "description": "Fetch data"
            },
            {
                "name": "task2",
                "description": "Process data (will fail)"
            },
            {
                "name": "task3",
                "description": "Store data (should not execute)"
            }
        ],
        "conditions": [
            {
                "name": "condition_task1_result",
                "description": "Evaluate task1 result",
                "source_task": "task1",
                "outcome": "success",
                "target_task_success": "task2",
                "target_task_failure": "end"
            },
            {
                "name": "condition_task2_result",
                "description": "Evaluate task2 result",
                "source_task": "task2",
                "outcome": "success",
                "target_task_success": "task3",
                "target_task_failure": "end"
            }
        ]
    }
}
"""


def test_successful_flow():
    """Test a flow that completes successfully"""
    print("\n" + "=" * 60)
    print("TEST 1: Successful Flow")
    print("=" * 60)
    
    flow_manager = FlowManager.from_json(test_flow_json)
    flow_manager.register_task_function("task1", fetch_data_task)
    flow_manager.register_task_function("task2", process_data_task)
    flow_manager.register_task_function("task3", store_data_task)
    
    result = flow_manager.execute()
    print(f"\nFinal Status: {result['status']}")
    assert result['status'] == 'completed', "Flow should complete successfully"
    print("✓ Test passed: Flow completed successfully")


def test_failed_flow():
    """Test a flow that fails at task2"""
    print("\n" + "=" * 60)
    print("TEST 2: Failed Flow (task2 fails)")
    print("=" * 60)
    
    flow_manager = FlowManager.from_json(test_flow_json)
    flow_manager.register_task_function("task1", fetch_data_task)
    flow_manager.register_task_function("task2", failing_task)  # This will fail
    flow_manager.register_task_function("task3", store_data_task)
    
    result = flow_manager.execute()
    print(f"\nFinal Status: {result['status']}")
    assert result['status'] == 'failed', "Flow should fail"
    assert len(result['execution_log']) == 2, "Only task1 and task2 should execute"
    assert result['execution_log'][0]['task'] == 'task1', "First task should be task1"
    assert result['execution_log'][1]['task'] == 'task2', "Second task should be task2"
    assert result['execution_log'][1]['status'] == 'failure', "task2 should fail"
    print("✓ Test passed: Flow failed correctly at task2")


def test_flow_from_file():
    """Test loading flow from JSON file"""
    print("\n" + "=" * 60)
    print("TEST 3: Load Flow from File")
    print("=" * 60)
    
    flow_manager = FlowManager.from_file("sample_flow.json")
    flow_manager.register_task_function("task1", fetch_data_task)
    flow_manager.register_task_function("task2", process_data_task)
    flow_manager.register_task_function("task3", store_data_task)
    
    result = flow_manager.execute()
    print(f"\nFinal Status: {result['status']}")
    assert result['status'] == 'completed', "Flow should complete successfully"
    print("✓ Test passed: Flow loaded from file and executed successfully")


if __name__ == "__main__":
    print("=" * 60)
    print("Flow Manager Test Suite")
    print("=" * 60)
    
    try:
        test_successful_flow()
        test_failed_flow()
        test_flow_from_file()
        
        print("\n" + "=" * 60)
        print("All tests passed! ✓")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")

