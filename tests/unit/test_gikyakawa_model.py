"""
Unit test for GikyakawaModel entity
"""
import pytest
from datetime import datetime
from src.models.gikyakawa_model import GikyakawaModel


def test_gikyakawa_model_creation():
    """Test creating a GikyakawaModel instance"""
    model = GikyakawaModel(
        modelId="test-model-1",
        modelPath="/path/to/model.pth",
        architecture="ResNet18",
        trainingDate=datetime.now(),
        referenceImageCount=200,
        accuracyThreshold=0.7
    )
    
    assert model.modelId == "test-model-1"
    assert model.modelPath == "/path/to/model.pth"
    assert model.architecture == "ResNet18"
    assert model.referenceImageCount == 200
    assert model.accuracyThreshold == 0.7


def test_gikyakawa_model_creation_with_defaults():
    """Test creating a GikyakawaModel instance with default threshold"""
    model = GikyakawaModel(
        modelId="test-model-2",
        modelPath="/path/to/model2.pth",
        architecture="ResNet50",
        trainingDate=datetime.now(),
        referenceImageCount=150
    )
    
    assert model.modelId == "test-model-2"
    assert model.modelPath == "/path/to/model2.pth"
    assert model.architecture == "ResNet50"
    assert model.referenceImageCount == 150
    assert model.accuracyThreshold == 0.7  # Default value


def test_gikyakawa_model_invalid_reference_count():
    """Test creating a GikyakawaModel with invalid reference image count"""
    with pytest.raises(ValueError):
        GikyakawaModel(
            modelId="test-model-3",
            modelPath="/path/to/model3.pth",
            architecture="ResNet18",
            trainingDate=datetime.now(),
            referenceImageCount=0,  # Invalid: zero
            accuracyThreshold=0.7
        )


def test_gikyakawa_model_invalid_threshold():
    """Test creating a GikyakawaModel with invalid threshold"""
    with pytest.raises(ValueError):
        GikyakawaModel(
            modelId="test-model-4",
            modelPath="/path/to/model4.pth",
            architecture="ResNet18",
            trainingDate=datetime.now(),
            referenceImageCount=200,
            accuracyThreshold=1.5  # Invalid: greater than 1.0
        )


def test_gikyakawa_model_to_dict():
    """Test converting GikyakawaModel to dictionary"""
    test_date = datetime(2023, 1, 1, 12, 0, 0)
    model = GikyakawaModel(
        modelId="test-model-5",
        modelPath="/path/to/model5.pth",
        architecture="ResNet18",
        trainingDate=test_date,
        referenceImageCount=200,
        accuracyThreshold=0.75,
        metadata={"name": "Test Model", "description": "A test model"}
    )
    
    model_dict = model.to_dict()
    
    assert model_dict["modelId"] == "test-model-5"
    assert model_dict["modelPath"] == "/path/to/model5.pth"
    assert model_dict["architecture"] == "ResNet18"
    assert model_dict["referenceImageCount"] == 200
    assert model_dict["accuracyThreshold"] == 0.75
    assert model_dict["metadata"] == {"name": "Test Model", "description": "A test model"}
    # The date should be in ISO format
    assert model_dict["trainingDate"] == "2023-01-01T12:00:00"


def test_gikyakawa_model_from_dict():
    """Test creating GikyakawaModel from dictionary"""
    model_data = {
        "modelId": "test-model-6",
        "modelPath": "/path/to/model6.pth",
        "architecture": "ResNet34",
        "trainingDate": "2023-01-01T12:00:00",
        "referenceImageCount": 180,
        "accuracyThreshold": 0.8,
        "metadata": {"custom_param": "value"}
    }
    
    model = GikyakawaModel.from_dict(model_data)
    
    assert model.modelId == "test-model-6"
    assert model.modelPath == "/path/to/model6.pth"
    assert model.architecture == "ResNet34"
    assert model.referenceImageCount == 180
    assert model.accuracyThreshold == 0.8
    assert model.metadata == {"custom_param": "value"}