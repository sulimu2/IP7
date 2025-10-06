"""
Integration test for model training workflow
This test should fail initially as the implementation doesn't exist yet.
"""
import pytest
import requests
import json


def test_training_workflow_integration():
    """Test the complete model training workflow"""
    # Step 1: Create a new model
    model_request = {
        "modelId": "integration-test-model",
        "name": "Integration Test Model",
        "description": "Model for integration testing",
        "architecture": "ResNet18"
    }
    
    create_response = requests.post(
        "http://localhost:8000/api/models",
        json=model_request,
        headers={"Content-Type": "application/json"}
    )
    
    # Should get a successful creation response
    assert create_response.status_code == 201
    create_data = create_response.json()
    assert create_data["modelId"] == "integration-test-model"
    
    # Step 2: Train the model with mock image paths
    train_request = {
        "referenceImagePaths": [
            "/path/to/mock/image1.jpg",
            "/path/to/mock/image2.jpg"
        ],
        "modelId": "integration-test-model",
        "epochs": 5,
        "batchSize": 8,
        "outputPath": "./models/integration-test-model.pth"
    }
    
    train_response = requests.post(
        "http://localhost:8000/api/train-model",
        json=train_request,
        headers={"Content-Type": "application/json"}
    )
    
    # Should get an accepted response (or an error about missing images)
    assert train_response.status_code in [202, 400]
    
    # Step 3: Save the model
    save_request = {
        "outputPath": "./models/integration-test-model.pth"
    }
    
    save_response = requests.post(
        "http://localhost:8000/api/models/integration-test-model/save",
        json=save_request,
        headers={"Content-Type": "application/json"}
    )
    
    # Should get success or error (depending on if training completed)
    assert save_response.status_code in [200, 404]