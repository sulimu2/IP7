"""
Run complete quickstart validation
"""
import pytest
from unittest.mock import Mock, patch
from src.services.model_management_service import ModelManagementService
from src.services.preprocessing_service import PreprocessingService
from src.services.similarity_service import SimilarityService
from src.services.training_service import TrainingService
from src.models.gikyakawa_model import GikyakawaModel
from datetime import datetime


def test_complete_quickstart_validation():
    """Validate the complete quickstart workflow from the documentation"""
    
    # Step 1: Create service instances (mocking for testing)
    model_service = ModelManagementService()
    preprocessing_service = Mock(spec=PreprocessingService)
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Step 2: Create a new model
    model = model_service.create_model(
        model_id="quickstart-model",
        name="Quickstart Model",
        description="Model for quickstart validation",
        architecture="resnet18"
    )
    
    # Validate the created model
    assert model.modelId == "quickstart-model"
    assert model.metadata["name"] == "Quickstart Model"
    assert model.architecture == "resnet18"
    
    # Step 3: Mock training process (since we can't run actual training in unit tests)
    # We'll directly set model properties to simulate a trained model
    model.referenceImageCount = 200  # Simulate training with 200 images
    model.trainingDate = datetime.now()
    
    # Step 4: Save the model
    model_file = model_service.save_model(
        model_id="quickstart-model",
        output_path="./models/quickstart-model.pth"
    )
    
    # Validate the saved model file
    assert model_file.fileId.startswith("file-quickstart-model")
    assert model_file.fileName == "quickstart-model.pth"
    assert model_file.filePath == "./models/quickstart-model.pth"
    assert model_file.modelFormat == ".pth"
    
    # Step 5: Mock the preprocessing service for similarity checking
    preprocessing_service.preprocess_image_from_path = Mock(return_value=None)  # Mock preprocessing
    
    # Step 6: Mock similarity calculation to return consistent results
    def mock_similarity_calc(image_path):
        # Return a score that should classify as "Gikyakawa-like" with default threshold (0.7)
        return 0.85
    
    # Patch the internal method to return consistent values
    with patch.object(similarity_service, '_simulate_similarity_calculation', side_effect=mock_similarity_calc):
        results = similarity_service.calculate_similarity(
            model_id="quickstart-model",
            image_paths=["/path/to/test-image1.jpg", "/path/to/test-image2.png"],
            threshold=0.7
        )
    
    # Validate similarity results
    assert len(results) == 2
    for result in results:
        assert result.similarityScore == 0.85
        assert result.classification == "Gikyakawa-like"  # Since 0.85 > 0.7
        assert 0.0 <= result.confidence <= 1.0
        assert result.modelUsed == "quickstart-model"
    
    # Step 7: Test the find_similar_images functionality
    top_results = similarity_service.find_similar_images(
        model_id="quickstart-model",
        image_paths=["/path/to/img1.jpg", "/path/to/img2.jpg", "/path/to/img3.jpg"],
        threshold=0.7,
        top_k=2
    )
    
    # Should return top 2 results
    assert len(top_results) == 2
    # All should be classified as Gikyakawa-like with our mock function
    for result in top_results:
        assert result.classification == "Gikyakawa-like"
        assert result.similarityScore == 0.85


def test_validation_steps():
    """Test the validation steps mentioned in the quickstart"""
    # Create service instances
    model_service = ModelManagementService()
    preprocessing_service = Mock(spec=PreprocessingService)
    similarity_service = SimilarityService(model_service, preprocessing_service)
    
    # Create a model
    model = model_service.create_model(
        model_id="validation-test-model",
        name="Validation Test Model",
        description="Model for validation testing",
        architecture="resnet18"
    )
    
    # Mock the similarity calculation to return various scores
    def mock_similarity_calc(image_path):
        if "gikyakawa" in image_path.lower():
            return 0.85  # High similarity for Gikyakawa-like images
        else:
            return 0.2   # Low similarity for non-Gikyakawa images
    
    # Test with both Gikyakawa-like and non-Gikyakawa images
    with patch.object(similarity_service, '_simulate_similarity_calculation', side_effect=mock_similarity_calc):
        results = similarity_service.calculate_similarity(
            model_id="validation-test-model",
            image_paths=[
                "/path/to/gikyakawa-image1.jpg",  # Should be classified as Gikyakawa-like
                "/path/to/other-image1.jpg"      # Should be classified as Not Gikyakawa-like
            ],
            threshold=0.7
        )
    
    # Validate results match expectations
    assert len(results) == 2
    
    # First result should be Gikyakawa-like (score 0.85 > threshold 0.7)
    assert results[0].classification == "Gikyakawa-like"
    assert results[0].similarityScore == 0.85
    
    # Second result should be Not Gikyakawa-like (score 0.2 < threshold 0.7)
    assert results[1].classification == "Not Gikyakawa-like"
    assert results[1].similarityScore == 0.2