"""
Performance tests for similarity matching speed
"""
import pytest
import time
from unittest.mock import Mock
from src.services.similarity_service import SimilarityService
from src.services.model_management_service import ModelManagementService
from src.services.preprocessing_service import PreprocessingService
from src.models.gikyakawa_model import GikyakawaModel
from datetime import datetime


def test_similarity_matching_performance():
    """Test similarity matching performance with multiple images"""
    # Create mocked services
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Mock a model to return when requested
    mock_model = Mock(spec=GikyakawaModel)
    mock_model.modelId = "perf-test-model"
    model_service.get_model.return_value = mock_model
    
    # Create a list of mock image paths
    test_image_paths = [f"/mock/path/image_{i}.jpg" for i in range(10)]
    
    # Record start time
    start_time = time.time()
    
    # Mock the internal similarity calculation to return a fixed value
    original_method = similarity_service._simulate_similarity_calculation
    def mock_similarity_calc(image_path):
        # Simulate a small delay to mimic actual processing
        time.sleep(0.01)  # 10ms per image for simulation
        return 0.8  # Fixed similarity score
    
    similarity_service._simulate_similarity_calculation = mock_similarity_calc
    
    try:
        results = similarity_service.calculate_similarity(
            model_id="perf-test-model",
            image_paths=test_image_paths,
            threshold=0.7
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should process 10 images, each taking ~10ms, so total should be < 150ms with some overhead
        assert execution_time < 0.2, f"Processing 10 images took too long: {execution_time:.2f}s"
        assert len(results) == 10, f"Expected 10 results, got {len(results)}"
        
    finally:
        # Restore the original method
        similarity_service._simulate_similarity_calculation = original_method


def test_find_similar_images_performance():
    """Test find similar images performance"""
    # Create mocked services
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Mock a model to return when requested
    mock_model = Mock(spec=GikyakawaModel)
    mock_model.modelId = "perf-test-model"
    model_service.get_model.return_value = mock_model
    
    # Create a larger list of mock image paths
    test_image_paths = [f"/mock/path/image_{i}.jpg" for i in range(20)]
    
    # Record start time
    start_time = time.time()
    
    # Mock the internal similarity calculation
    def mock_similarity_calc(image_path):
        # Simulate a small delay
        time.sleep(0.005)  # 5ms per image
        # Return different scores to test sorting
        idx = int(image_path.split('_')[-1].split('.')[0])
        return 0.9 - (idx * 0.02)  # Decreasing scores
    
    similarity_service._simulate_similarity_calculation = mock_similarity_calc
    
    try:
        results = similarity_service.find_similar_images(
            model_id="perf-test-model",
            image_paths=test_image_paths,
            threshold=0.7,
            top_k=5
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should process 20 images and return top 5
        assert execution_time < 0.2, f"Processing 20 images for top-5 took too long: {execution_time:.2f}s"
        assert len(results) == 5, f"Expected 5 results, got {len(results)}"
        
        # Results should be sorted by similarity score (descending)
        for i in range(len(results) - 1):
            assert results[i].similarityScore >= results[i+1].similarityScore
        
    finally:
        # Restore the original method
        similarity_service._simulate_similarity_calculation = original_method


def test_similarity_matching_single_image():
    """Test performance of single image similarity matching"""
    # Create mocked services
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Mock a model to return when requested
    mock_model = Mock(spec=GikyakawaModel)
    mock_model.modelId = "perf-test-model"
    model_service.get_model.return_value = mock_model
    
    # Test with a single image
    test_image_path = "/mock/path/single_image.jpg"
    
    # Record start time
    start_time = time.time()
    
    # Mock the internal similarity calculation
    def mock_similarity_calc(image_path):
        return 0.75
    
    similarity_service._simulate_similarity_calculation = mock_similarity_calc
    
    try:
        results = similarity_service.calculate_similarity(
            model_id="perf-test-model",
            image_paths=[test_image_path],
            threshold=0.7
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Single image should be very fast (< 50ms)
        assert execution_time < 0.05, f"Processing single image took too long: {execution_time:.2f}s"
        assert len(results) == 1, f"Expected 1 result, got {len(results)}"
        assert results[0].classification == "Gikyakawa-like"  # Score 0.75 > threshold 0.7
        
    finally:
        # Restore the original method
        similarity_service._simulate_similarity_calculation = original_method