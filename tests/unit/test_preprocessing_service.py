"""
Unit test for preprocessing service
"""
import pytest
import numpy as np
import torch
from unittest.mock import Mock, patch, mock_open
from src.services.preprocessing_service import PreprocessingService


def test_preprocessing_service_initialization():
    """Test initializing PreprocessingService"""
    preprocessing_service = PreprocessingService()
    
    # Check that transforms are created
    assert hasattr(preprocessing_service, 'basic_transform')
    assert hasattr(preprocessing_service, 'augmentation_transform')


def test_load_image_success():
    """Test loading an image successfully"""
    preprocessing_service = PreprocessingService()
    
    # Mock cv2.imread to return a valid image array
    with patch('src.services.preprocessing_service.cv2.imread') as mock_imread, \
         patch('src.services.preprocessing_service.cv2.cvtColor') as mock_cvtcolor:
        
        mock_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        mock_imread.return_value = mock_image
        mock_cvtcolor.return_value = mock_image  # Return same for RGB conversion
        
        result = preprocessing_service.load_image("/fake/path.jpg")
        
        mock_imread.assert_called_once_with("/fake/path.jpg")
        assert isinstance(result, np.ndarray)


def test_load_image_failure():
    """Test loading an image that doesn't exist"""
    preprocessing_service = PreprocessingService()
    
    # Mock cv2.imread to return None (indicating failure)
    with patch('src.services.preprocessing_service.cv2.imread', return_value=None):
        with pytest.raises(ValueError, match="Could not load image from /fake/nonexistent.jpg"):
            preprocessing_service.load_image("/fake/nonexistent.jpg")


def test_preprocess_image():
    """Test preprocessing an image"""
    preprocessing_service = PreprocessingService()
    
    # Create a mock image
    mock_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    # The function should return a tensor
    result = preprocessing_service.preprocess_image(mock_image)
    
    assert isinstance(result, torch.Tensor)
    # Output should be (C, H, W) format after preprocessing
    assert len(result.shape) == 3


def test_batch_preprocess():
    """Test preprocessing a batch of images"""
    preprocessing_service = PreprocessingService()
    
    # Mock the preprocessing method
    with patch.object(preprocessing_service, 'preprocess_image_from_path') as mock_preprocess:
        mock_preprocess.return_value = torch.randn(3, 224, 224)  # Mock tensor output
        
        image_paths = ["/path/to/img1.jpg", "/path/to/img2.jpg", "/path/to/img3.jpg"]
        results = preprocessing_service.batch_preprocess(image_paths)
        
        assert len(results) == 3
        assert all(isinstance(r, torch.Tensor) for r in results)
        assert mock_preprocess.call_count == 3


def test_create_augmented_samples():
    """Test creating augmented samples from a single image"""
    preprocessing_service = PreprocessingService()
    
    # Create a mock image
    mock_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    # Mock the load_image method
    with patch.object(preprocessing_service, 'load_image', return_value=mock_image):
        augmented_samples = preprocessing_service.create_augmented_samples(
            "/fake/path.jpg", num_samples=3
        )
        
        assert len(augmented_samples) == 3
        assert all(isinstance(sample, torch.Tensor) for sample in augmented_samples)