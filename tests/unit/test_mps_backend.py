"""
Unit test for MPS backend integration
"""
import pytest
import torch
from unittest.mock import patch, Mock
from src.lib.mps_backend import MPSBackend, get_mps_backend, get_device, move_to_device


def test_mps_backend_initialization():
    """Test MPS backend initialization"""
    with patch('torch.backends.mps.is_available') as mock_mps_available:
        mock_mps_available.return_value = True
        
        backend = MPSBackend()
        
        assert backend.mps_available is True
        assert str(backend.device) == "mps"


def test_mps_backend_cpu_fallback():
    """Test MPS backend falls back to CPU when MPS is not available"""
    with patch('torch.backends.mps.is_available') as mock_mps_available:
        mock_mps_available.return_value = False
        
        backend = MPSBackend()
        
        assert backend.mps_available is False
        assert str(backend.device) == "cpu"


def test_get_device():
    """Test get_device function"""
    with patch('torch.backends.mps.is_available') as mock_mps_available:
        mock_mps_available.return_value = True
        
        device = get_device()
        
        assert str(device) == "mps"


def test_move_to_device():
    """Test move_to_device function"""
    with patch('torch.backends.mps.is_available') as mock_mps_available:
        mock_mps_available.return_value = True
        
        # Create a tensor on CPU
        tensor = torch.randn(2, 2)
        moved_tensor = move_to_device(tensor)
        
        # Should move to MPS if available
        if torch.backends.mps.is_available():
            assert moved_tensor.device.type == "mps"
        else:
            assert moved_tensor.device.type == "cpu"


def test_move_to_device_module():
    """Test move_to_device function with neural network module"""
    with patch('torch.backends.mps.is_available') as mock_mps_available:
        mock_mps_available.return_value = True
        
        # Create a simple module
        module = torch.nn.Linear(2, 2)
        moved_module = move_to_device(module)
        
        # Should move to MPS if available
        expected_device = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
        assert next(moved_module.parameters()).device == expected_device


def test_mps_backend_optimize_model_for_inference():
    """Test optimize_model_for_inference function"""
    with patch('torch.backends.mps.is_available') as mock_mps_available:
        mock_mps_available.return_value = True
        
        backend = MPSBackend()
        
        # Create a simple model
        model = torch.nn.Linear(2, 2)
        optimized_model = backend.optimize_model_for_inference(model)
        
        # Check that the model is moved to the appropriate device
        expected_device = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
        assert next(optimized_model.parameters()).device == expected_device
        
        # Check that the model is in evaluation mode
        assert optimized_model.training is False


def test_get_mps_backend():
    """Test the factory function for MPS backend"""
    backend = get_mps_backend()
    assert isinstance(backend, MPSBackend)


def test_mps_backend_clear_cache():
    """Test clear_cache function"""
    with patch('torch.backends.mps.is_available') as mock_mps_available, \
         patch('torch.mps.empty_cache') as mock_empty_cache:
        
        mock_mps_available.return_value = True
        
        backend = MPSBackend()
        backend.clear_cache()
        
        if torch.backends.mps.is_available():
            mock_empty_cache.assert_called_once()