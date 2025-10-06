"""
Unit test for similarity service
"""
import pytest
from unittest.mock import Mock, patch
from src.services.similarity_service import SimilarityService
from src.services.model_management_service import ModelManagementService
from src.services.preprocessing_service import PreprocessingService
from src.models.gikyakawa_model import GikyakawaModel
from datetime import datetime


def test_similarity_service_initialization():
    """Test initializing SimilarityService with required services"""
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    assert similarity_service.model_service is model_service
    assert similarity_service.preprocessing_service is preprocessing_service


def test_calculate_similarity_model_not_found():
    """Test calculate_similarity when model doesn't exist"""
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    # Configure the model service to return None (model not found)
    model_service.get_model.return_value = None
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    with pytest.raises(ValueError, match="Model with ID test-model not found"):
        similarity_service.calculate_similarity("test-model", ["/path/to/image.jpg"])


def test_calculate_similarity_with_images():
    """Test calculate_similarity with valid inputs"""
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    # Configure the model service to return a mock model
    mock_model = Mock(spec=GikyakawaModel)
    mock_model.modelId = "test-model"
    model_service.get_model.return_value = mock_model
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Mock the private similarity calculation method to return a fixed value
    with patch.object(similarity_service, '_simulate_similarity_calculation', return_value=0.85):
        results = similarity_service.calculate_similarity(
            "test-model", 
            ["/path/to/image1.jpg", "/path/to/image2.jpg"],
            threshold=0.7
        )
    
    # Should return 2 results
    assert len(results) == 2
    # Both should be classified as Gikyakawa-like since score (0.85) > threshold (0.7)
    for result in results:
        assert result.classification == "Gikyakawa-like"
        assert result.similarityScore == 0.85
        assert result.confidence >= 0.5  # Based on our implementation in the service


def test_find_similar_images():
    """Test find_similar_images functionality"""
    model_service = Mock(spec=ModelManagementService)
    preprocessing_service = Mock(spec=PreprocessingService)
    
    # Configure the model service to return a mock model
    mock_model = Mock(spec=GikyakawaModel)
    mock_model.modelId = "test-model"
    model_service.get_model.return_value = mock_model
    
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Mock the similarity calculation to return different scores
    def mock_similarity_calc(image_path):
        if "high" in image_path:
            return 0.9
        elif "medium" in image_path:
            return 0.75
        else:
            return 0.4
    
    with patch.object(similarity_service, '_simulate_similarity_calculation', side_effect=mock_similarity_calc):
        results = similarity_service.find_similar_images(
            "test-model",
            ["/path/to/high_sim.jpg", "/path/to/low_sim.jpg", "/path/to/medium_sim.jpg"],
            threshold=0.7,
            top_k=2  # Should return top 2
        )
    
    # Should return top 2 results, sorted by similarity score
    assert len(results) == 2
    # First result should be the highest similarity
    assert results[0].similarityScore == 0.9
    assert results[1].similarityScore == 0.75