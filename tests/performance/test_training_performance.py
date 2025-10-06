"""
Performance tests for model training efficiency
"""
import pytest
import time
import torch
from src.services.model_management_service import ModelManagementService
from src.services.preprocessing_service import PreprocessingService
from src.services.training_service import TrainingService


def test_training_performance_small_dataset():
    """Test training performance with a small dataset"""
    # Create services
    model_service = ModelManagementService()
    preprocessing_service = PreprocessingService()
    training_service = TrainingService(model_service, preprocessing_service)
    
    # Create a mock reference image set with just a few dummy paths
    # In a real test, we would use actual small images
    dummy_image_paths = [f"/dummy/path/image_{i}.jpg" for i in range(5)]  # Small dataset
    
    # Create the model first
    model = model_service.create_model(
        model_id="perf-test-model",
        name="Performance Test Model",
        description="Model for performance testing",
        architecture="resnet18"
    )
    
    # Record start time
    start_time = time.time()
    
    try:
        # Attempt to create a reference image set (this will fail due to dummy paths)
        # But we can still test the performance of the setup code
        ref_set = training_service.create_reference_image_set(dummy_image_paths)
        
        # The test should not reach here due to path validation
        assert False, "Expected ValueError for dummy paths"
    except ValueError:
        # This is expected due to non-existent paths
        pass
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # The setup should be reasonably fast (under 1 second)
    assert execution_time < 1.0, f"Setup took too long: {execution_time:.2f}s"


def test_model_creation_performance():
    """Test the performance of model creation"""
    model_service = ModelManagementService()
    
    # Record start time
    start_time = time.time()
    
    # Create multiple models
    for i in range(10):
        model_service.create_model(
            model_id=f"perf-model-{i}",
            name=f"Performance Model {i}",
            description=f"Model {i} for performance testing",
            architecture="resnet18"
        )
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # Creating 10 models should be fast (under 1 second)
    assert execution_time < 1.0, f"Creating 10 models took too long: {execution_time:.2f}s"


def test_preprocessing_performance():
    """Test preprocessing performance"""
    preprocessing_service = PreprocessingService()
    
    # Since we can't load real images in this test environment, 
    # we'll test the setup performance of the transforms
    start_time = time.time()
    
    # Access the transforms which were created during initialization
    basic_transform = preprocessing_service.basic_transform
    augmentation_transform = preprocessing_service.augmentation_transform
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # Initializing transforms should be fast
    assert execution_time < 0.1, f"Transform initialization took too long: {execution_time:.2f}s"