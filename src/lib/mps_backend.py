"""
MPS backend integration for M4 chip optimization
"""
import torch
from typing import Optional, Any
import os


class MPSBackend:
    """
    Class to handle MPS (Metal Performance Shaders) backend for M4 chip optimization
    """
    
    def __init__(self):
        self.mps_available = False
        self.device: Optional[torch.device] = None
        self._setup_backend()
    
    def _setup_backend(self):
        """
        Setup the MPS backend if available
        """
        if torch.backends.mps.is_available():
            self.mps_available = True
            self.device = torch.device("mps")
            print("MPS backend is available and will be used for acceleration")
        else:
            self.device = torch.device("cpu")
            print("MPS backend is not available, using CPU")
    
    def get_device(self) -> torch.device:
        """
        Get the appropriate device (MPS or CPU) based on availability
        """
        return self.device or torch.device("cpu")
    
    def move_to_device(self, tensor_or_module: Any) -> Any:
        """
        Move a tensor or module to the appropriate device
        """
        if hasattr(tensor_or_module, 'to'):
            return tensor_or_module.to(self.get_device())
        return tensor_or_module
    
    def is_mps_available(self) -> bool:
        """
        Check if MPS backend is available
        """
        return self.mps_available
    
    def optimize_model_for_inference(self, model: torch.nn.Module) -> torch.nn.Module:
        """
        Apply optimizations to a model for inference on M4 chip
        """
        # Move model to appropriate device
        model = self.move_to_device(model)
        
        # If MPS is available, model is already on the fast device
        # Additional optimizations could be applied here if needed
        model.eval()  # Set to evaluation mode
        return model
    
    def create_tensor(self, data: Any) -> torch.Tensor:
        """
        Create a tensor and move it to the appropriate device
        """
        tensor = torch.tensor(data)
        return self.move_to_device(tensor)
    
    def clear_cache(self):
        """
        Clear MPS cache to free up memory
        """
        if self.mps_available:
            torch.mps.empty_cache()


def get_mps_backend() -> MPSBackend:
    """
    Factory function to get an MPS backend instance
    """
    return MPSBackend()


# Global instance for convenience
mps_backend = get_mps_backend()


def get_device() -> torch.device:
    """
    Convenience function to get the appropriate device
    """
    return mps_backend.get_device()


def move_to_device(tensor_or_module: Any) -> Any:
    """
    Convenience function to move tensor or module to appropriate device
    """
    return mps_backend.move_to_device(tensor_or_module)