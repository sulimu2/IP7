"""
Image loader and dataset implementation
"""
import torch
from torch.utils.data import Dataset
import cv2
from PIL import Image
import os
from typing import List, Tuple, Optional, Callable
import numpy as np


class GikyakawaDataset(Dataset):
    """
    Dataset class for loading Gikyakawa images with optional augmentation
    """
    
    def __init__(self, 
                 image_paths: List[str], 
                 transform: Optional[Callable] = None,
                 augment_prob: float = 0.5):
        """
        Initialize the dataset
        
        Args:
            image_paths: List of paths to image files
            transform: Optional transform to apply to images
            augment_prob: Probability of applying augmentation
        """
        self.image_paths = image_paths
        self.transform = transform
        self.augment_prob = augment_prob
        
        # Validate that all image paths exist
        for path in self.image_paths:
            if not os.path.exists(path):
                raise ValueError(f"Image path does not exist: {path}")
    
    def __len__(self) -> int:
        """Return the number of images in the dataset"""
        return len(self.image_paths)
    
    def __getitem__(self, idx: int) -> torch.Tensor:
        """
        Get an image tensor at the specified index
        
        Args:
            idx: Index of the image to retrieve
            
        Returns:
            torch.Tensor: The image tensor after applying transforms
        """
        image_path = self.image_paths[idx]
        
        # Load the image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        # Convert from BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Convert to PIL Image for transforms
        image = Image.fromarray(image)
        
        if self.transform:
            # Convert PIL image back to numpy for albumentations
            image_np = np.array(image)
            transformed = self.transform(image=image_np)
            image_tensor = transformed['image']
        else:
            # Convert PIL to tensor directly if no transforms
            image_tensor = torch.from_numpy(np.array(image)).permute(2, 0, 1).float() / 255.0
        
        return image_tensor


def create_triplet_dataset(image_paths: List[str], transform: Optional[Callable] = None) -> GikyakawaDataset:
    """
    Create a dataset suitable for triplet loss training (anchor, positive, negative)
    """
    return GikyakawaDataset(image_paths, transform)


def load_image_paths_from_directory(directory: str, extensions: Tuple[str, ...] = ('.jpg', '.jpeg', '.png', '.bmp')) -> List[str]:
    """
    Load all image paths from a directory
    
    Args:
        directory: Path to the directory containing images
        extensions: Tuple of valid image extensions
        
    Returns:
        List[str]: List of image file paths
    """
    image_paths = []
    
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(extensions):
                image_paths.append(os.path.join(root, file))
    
    return image_paths