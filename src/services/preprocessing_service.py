"""
Service: Image Preprocessing Service with Data Augmentation
Handles image loading, preprocessing, and augmentation
"""
import cv2
import torch
import numpy as np
from PIL import Image
from typing import List, Dict, Any, Tuple
import albumentations as A
from albumentations.pytorch import ToTensorV2
from ..config import PREPROCESSING_RESIZE, PREPROCESSING_NORMALIZE_MEAN, PREPROCESSING_NORMALIZE_STD


class PreprocessingService:
    def __init__(self):
        # Define the basic preprocessing pipeline (without augmentation)
        self.basic_transform = A.Compose([
            A.Resize(height=PREPROCESSING_RESIZE[0], width=PREPROCESSING_RESIZE[1]),
            A.Normalize(mean=PREPROCESSING_NORMALIZE_MEAN, std=PREPROCESSING_NORMALIZE_STD),
            ToTensorV2(),
        ])
        
        # Define the augmentation pipeline
        self.augmentation_transform = A.Compose([
            A.Resize(height=PREPROCESSING_RESIZE[0], width=PREPROCESSING_RESIZE[1]),
            A.HorizontalFlip(p=0.5),
            A.RandomBrightnessContrast(p=0.2),
            A.HueSaturationValue(p=0.2),
            A.Rotate(limit=15, p=0.2),
            A.Normalize(mean=PREPROCESSING_NORMALIZE_MEAN, std=PREPROCESSING_NORMALIZE_STD),
            ToTensorV2(),
        ])
    
    def load_image(self, image_path: str) -> np.ndarray:
        """Load an image from file path and return as numpy array"""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        # Convert from BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return image
    
    def preprocess_image(self, image: np.ndarray, augment: bool = False) -> torch.Tensor:
        """Preprocess an image using the appropriate transform"""
        transform = self.augmentation_transform if augment else self.basic_transform
        transformed = transform(image=image)
        return transformed["image"]
    
    def preprocess_image_from_path(self, image_path: str, augment: bool = False) -> torch.Tensor:
        """Load and preprocess an image from a file path"""
        image = self.load_image(image_path)
        return self.preprocess_image(image, augment)
    
    def batch_preprocess(self, image_paths: List[str], augment: bool = False) -> List[torch.Tensor]:
        """Preprocess a batch of images"""
        processed_images = []
        for path in image_paths:
            try:
                processed_img = self.preprocess_image_from_path(path, augment)
                processed_images.append(processed_img)
            except Exception as e:
                print(f"Error preprocessing image {path}: {str(e)}")
                continue
        return processed_images
    
    def create_augmented_samples(self, image_path: str, num_samples: int = 5) -> List[torch.Tensor]:
        """Create augmented versions of a single image"""
        image = self.load_image(image_path)
        augmented_images = []
        
        for _ in range(num_samples):
            augmented = self.preprocess_image(image, augment=True)
            augmented_images.append(augmented)
        
        return augmented_images