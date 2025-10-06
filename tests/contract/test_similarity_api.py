"""
Contract test for POST /api/similarity-check endpoint
This test should fail initially as the implementation doesn't exist yet.
"""
import pytest
import requests
import json


def test_post_similarity_check_contract():
    """Test the contract for POST /api/similarity-check"""
    # Define the expected request structure
    request_body = {
        "modelId": "gikyakawa-model-v1",
        "imagePaths": [
            "/path/to/test-image1.jpg",
            "/path/to/test-image2.png"
        ],
        "threshold": 0.7
    }
    
    # Send request to the API (this should fail initially)
    response = requests.post(
        "http://localhost:8000/api/similarity-check",
        json=request_body,
        headers={"Content-Type": "application/json"}
    )
    
    # Validate response structure based on contract
    assert response.status_code in [200, 404], f"Expected 200 or 404, got {response.status_code}"
    
    if response.status_code == 200:
        response_data = response.json()
        assert "requestId" in response_data
        assert "modelId" in response_data
        assert "results" in response_data
        assert "timestamp" in response_data
        
        # Validate data types
        assert isinstance(response_data["requestId"], str)
        assert isinstance(response_data["modelId"], str)
        assert isinstance(response_data["results"], list)
        assert isinstance(response_data["timestamp"], str)
        
        # Validate results structure
        for result in response_data["results"]:
            assert "imagePath" in result
            assert "similarityScore" in result
            assert "classification" in result
            assert "confidence" in result
            
            # Validate result data types
            assert isinstance(result["imagePath"], str)
            assert isinstance(result["similarityScore"], float)
            assert isinstance(result["classification"], str)
            assert isinstance(result["confidence"], float)
            
            # Validate classification values
            assert result["classification"] in ["Gikyakawa-like", "Not Gikyakawa-like"]
            
            # Validate similarity score range
            assert 0.0 <= result["similarityScore"] <= 1.0
            
    elif response.status_code == 404:
        response_data = response.json()
        assert "error" in response_data
        assert "message" in response_data
        assert "details" in response_data