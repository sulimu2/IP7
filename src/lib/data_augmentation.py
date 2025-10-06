"""
Data augmentation implementation using albumentations
"""
import albumentations as A
from typing import Dict, Any, List
import cv2
import numpy as np


class DataAugmentation:
    """
    Data augmentation class to prevent overfitting with limited dataset
    """
    
    def __init__(self, 
                 rotation_limit: int = 15,
                 brightness_limit: float = 0.2,
                 contrast_limit: float = 0.2,
                 saturation_limit: float = 0.2,
                 horizontal_flip_prob: float = 0.5,
                 vertical_flip_prob: float = 0.1):
        
        self.rotation_limit = rotation_limit
        self.brightness_limit = brightness_limit
        self.contrast_limit = contrast_limit
        self.saturation_limit = saturation_limit
        self.horizontal_flip_prob = horizontal_flip_prob
        self.vertical_flip_prob = vertical_flip_prob
        
        # Define the augmentation pipeline
        self.transform = A.Compose([
            A.HorizontalFlip(p=self.horizontal_flip_prob),
            A.VerticalFlip(p=self.vertical_flip_prob),
            A.RandomBrightnessContrast(
                brightness_limit=self.brightness_limit, 
                contrast_limit=self.contrast_limit, 
                p=0.4
            ),
            A.HueSaturationValue(
                hue_shift_limit=10, 
                sat_shift_limit=self.saturation_limit, 
                val_shift_limit=self.saturation_limit, 
                p=0.4
            ),
            A.Rotate(limit=self.rotation_limit, p=0.4),
            A.OneOf([
                A.OpticalDistortion(p=0.3),
                A.GridDistortion(p=0.1),
                A.PiecewiseAffine(p=0.3),
            ], p=0.2),
            A.OneOf([
                A.CLAHE(clip_limit=2),
                A.Sharpen(),
                A.Emboss(),
                A.RandomBrightnessContrast(),
            ], p=0.3),
            A.OneOf([
                A.GaussNoise(p=0.3),
                A.GaussNoise(p=0.3),
            ], p=0.2),
        ])
    
    def augment_image(self, image: np.ndarray) -> np.ndarray:
        """
        Apply augmentation to a single image
        """
        augmented = self.transform(image=image)
        return augmented['image']
    
    def augment_batch(self, images: List[np.ndarray]) -> List[np.ndarray]:
        """
        Apply augmentation to a batch of images
        """
        augmented_images = []
        for image in images:
            augmented_img = self.augment_image(image)
            augmented_images.append(augmented_img)
        return augmented_images
    
    def get_transform(self):
        """
        Return the augmentation transform for use in data loaders
        """
        return self.transform


def get_default_augmentation() -> DataAugmentation:
    """
    Factory function to create a default data augmentation pipeline
    """
    return DataAugmentation()