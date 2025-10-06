"""
Integration test for model management workflow
This test should fail initially as the implementation doesn't exist yet.
"""
import pytest
import requests
import json


def test_model_management_workflow_integration():
    """Test the complete model management workflow"""
    # Step 1: Create a new model
    model_request = {
        "modelId": "management-test-model",
        "name": "Management Test Model",
        "description": "Model for management testing",
        "architecture": "ResNet18",
        "parameters": {
            "inputSize": [3, 224, 224],
            "preprocessing": {
                "resize": [224, 224],
                "normalize": {
                    "mean": [0.485, 0.456, 0.406],
                    "std": [0.229, 0.224, 0.225]
                }
            }
        }
    }
    
    create_response = requests.post(
        "http://localhost:8000/api/models",
        json=model_request,
        headers={"Content-Type": "application/json"}
    )
    
    # Should get a successful creation response
    assert create_response.status_code == 201
    create_data = create_response.json()
    assert create_data["modelId"] == "management-test-model"
    
    # Step 2: Retrieve the model
    get_response = requests.get("http://localhost:8000/api/models/management-test-model")
    
    # Should get model details
    assert get_response.status_code in [200, 404]
    
    if get_response.status_code == 200:
        get_data = get_response.json()
        assert get_data["modelId"] == "management-test-model"
    
    # Step 3: Save the model
    save_request = {
        "outputPath": "./models/management-test-model.pth"
    }
    
    save_response = requests.post(
        "http://localhost:8000/api/models/management-test-model/save",
        json=save_request,
        headers={"Content-Type": "application/json"}
    )
    
    # Should get success if model exists or 404 if it doesn't
    assert save_response.status_code in [200, 404]