"""
Service: Similarity Matching Service
Calculates similarity scores between input images and trained Gikyakawa model features
"""
import torch
import torch.nn.functional as F
from typing import List, Dict, Any
from ..models.image_similarity_result import ImageSimilarityResult
from ..models.gikyakawa_model import GikyakawaModel
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from datetime import datetime
import uuid


class SimilarityService:
    def __init__(self, model_service: ModelManagementService, preprocessing_service: PreprocessingService):
        self.model_service = model_service
        self.preprocessing_service = preprocessing_service
    
    def calculate_similarity(self, model_id: str, image_paths: List[str], threshold: float = 0.7) -> List[ImageSimilarityResult]:
        """Calculate similarity scores for a list of images against a trained model"""
        # Validation
        if not model_id or not isinstance(model_id, str):
            raise ValueError("Model ID must be a non-empty string")
        
        if not image_paths:
            raise ValueError("Image paths list cannot be empty")
        
        if not all(isinstance(path, str) for path in image_paths):
            raise ValueError("All image paths must be strings")
        
        if not isinstance(threshold, (int, float)) or not (0.0 <= threshold <= 1.0):
            raise ValueError("Threshold must be a number between 0.0 and 1.0")
        
        # Get the model
        model = self.model_service.get_model(model_id)
        if not model:
            raise ValueError(f"Model with ID {model_id} not found")
        
        results = []
        for image_path in image_paths:
            if not image_path:
                raise ValueError(f"Image path cannot be empty: {image_path}")
            
            try:
                # In a real implementation, we would:
                # 1. Load the trained model
                # 2. Preprocess the input image
                # 3. Extract features using the model
                # 4. Compare with reference features
                # 5. Calculate similarity score
                
                # For this implementation, we'll simulate the process
                similarity_score = self._simulate_similarity_calculation(image_path)
                
                # Ensure similarity score is within valid range
                similarity_score = max(0.0, min(1.0, similarity_score))
                
                classification = "Gikyakawa-like" if similarity_score >= threshold else "Not Gikyakawa-like"
                
                # Estimate confidence based on distance from threshold
                confidence = abs(similarity_score - threshold) + 0.5
                confidence = min(confidence, 1.0)  # Cap at 1.0
                
                result = ImageSimilarityResult(
                    resultId=f"result-{uuid.uuid4()}",
                    inputImage=image_path,
                    similarityScore=similarity_score,
                    classification=classification,
                    confidence=confidence,
                    processedDate=datetime.now(),
                    modelUsed=model_id
                )
                
                results.append(result)
            except Exception as e:
                raise RuntimeError(f"Failed to calculate similarity for image {image_path}: {str(e)}")
        
        return results
    
    def _simulate_similarity_calculation(self, image_path: str) -> float:
        """Simulate similarity calculation (in real implementation, this would use the trained model)"""
        # This is a placeholder - in reality, this would:
        # 1. Load the trained model from storage
        # 2. Preprocess the image using the same preprocessing used during training
        # 3. Extract features using the trained model
        # 4. Compare the features to reference features using a similarity metric
        
        # For simulation, we'll return a random score between 0.1 and 0.9
        # In a real implementation, this would be based on actual feature comparison
        import random
        return round(random.uniform(0.1, 0.9), 2)
    
    def find_similar_images(self, model_id: str, image_paths: List[str], 
                           threshold: float = 0.7, top_k: int = 5) -> List[ImageSimilarityResult]:
        """Find the most similar images from a list based on the model"""
        all_results = self.calculate_similarity(model_id, image_paths, threshold)
        
        # Sort by similarity score in descending order and return top_k
        sorted_results = sorted(all_results, key=lambda x: x.similarityScore, reverse=True)
        return sorted_results[:top_k]