"""
Contract test for POST /api/train-model endpoint
This test should fail initially as the implementation doesn't exist yet.
"""
import pytest
import requests
import json


def test_post_train_model_contract():
    """Test the contract for POST /api/train-model"""
    # Define the expected request structure
    request_body = {
        "referenceImagePaths": [
            "/path/to/image1.jpg",
            "/path/to/image2.png"
        ],
        "modelId": "gikyakawa-model-v1",
        "epochs": 50,
        "batchSize": 32,
        "learningRate": 0.001,
        "validationSplit": 0.2,
        "outputPath": "/path/to/save/model.pth"
    }
    
    # Send request to the API (this should fail initially)
    response = requests.post(
        "http://localhost:8000/api/train-model",
        json=request_body,
        headers={"Content-Type": "application/json"}
    )
    
    # Validate response structure based on contract
    assert response.status_code in [202, 400], f"Expected 202 or 400, got {response.status_code}"
    
    if response.status_code == 202:
        response_data = response.json()
        assert "trainingId" in response_data
        assert "status" in response_data
        assert "modelId" in response_data
        assert "estimatedCompletion" in response_data
        
        # Validate data types
        assert isinstance(response_data["trainingId"], str)
        assert isinstance(response_data["status"], str)
        assert isinstance(response_data["modelId"], str)
        assert isinstance(response_data["estimatedCompletion"], str)
        
        # Validate status value
        assert response_data["status"] == "started"
        
    elif response.status_code == 400:
        response_data = response.json()
        assert "error" in response_data
        assert "message" in response_data
        assert "details" in response_data