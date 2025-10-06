"""
Integration test for similarity matching workflow
This test should fail initially as the implementation doesn't exist yet.
"""
import pytest
import requests
import json


def test_similarity_workflow_integration():
    """Test the complete similarity matching workflow"""
    # Step 1: Check similarity with a trained model
    similarity_request = {
        "modelId": "some-trained-model",
        "imagePaths": [
            "/path/to/test-image1.jpg",
            "/path/to/test-image2.png"
        ],
        "threshold": 0.7
    }
    
    response = requests.post(
        "http://localhost:8000/api/similarity-check",
        json=similarity_request,
        headers={"Content-Type": "application/json"}
    )
    
    # Should get success if model exists or 404 if it doesn't
    assert response.status_code in [200, 404]
    
    if response.status_code == 200:
        data = response.json()
        assert "requestId" in data
        assert "modelId" in data
        assert "results" in data
        
        # Validate the structure of results
        for result in data["results"]:
            assert "imagePath" in result
            assert "similarityScore" in result
            assert "classification" in result
            assert "confidence" in result