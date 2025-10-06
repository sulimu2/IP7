"""
Service: Model Management Service
Handles model lifecycle: creation, retrieval, saving, etc.
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, Optional
from ..models.gikyakawa_model import GikyakawaModel
from ..models.trained_model_file import TrainedModelFile
from ..config import STORAGE_MODEL_DIR


class ModelManagementService:
    def __init__(self):
        self.models: Dict[str, GikyakawaModel] = {}
        self.model_files: Dict[str, TrainedModelFile] = {}
    
    def create_model(self, model_id: str, name: str, description: str, architecture: str, 
                     parameters: Optional[Dict[str, Any]] = None) -> GikyakawaModel:
        """Create a new model instance"""
        # Validation
        if not model_id or not isinstance(model_id, str):
            raise ValueError("Model ID must be a non-empty string")
        
        if not name or not isinstance(name, str):
            raise ValueError("Model name must be a non-empty string")
            
        if not architecture or not isinstance(architecture, str):
            raise ValueError("Architecture must be a non-empty string")
        
        if model_id in self.models:
            raise ValueError(f"Model with ID {model_id} already exists")
        
        model = GikyakawaModel(
            modelId=model_id,
            modelPath=os.path.join(STORAGE_MODEL_DIR, f"{model_id}.pth"),
            architecture=architecture,
            trainingDate=datetime.now(),
            referenceImageCount=0,  # Will be set during training
            metadata={
                "name": name,
                "description": description,
                "parameters": parameters or {}
            }
        )
        
        self.models[model_id] = model
        return model
    
    def get_model(self, model_id: str) -> Optional[GikyakawaModel]:
        """Retrieve a model by ID"""
        if not model_id or not isinstance(model_id, str):
            raise ValueError("Model ID must be a non-empty string")
        
        return self.models.get(model_id)
    
    def save_model(self, model_id: str, output_path: str, include_optimizer_state: bool = False) -> TrainedModelFile:
        """Save a trained model to persistent storage"""
        # Validation
        if not model_id or not isinstance(model_id, str):
            raise ValueError("Model ID must be a non-empty string")
        
        if not output_path or not isinstance(output_path, str):
            raise ValueError("Output path must be a non-empty string")
        
        model = self.get_model(model_id)
        if not model:
            raise ValueError(f"Model with ID {model_id} not found")
        
        try:
            # Create the model directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # In a real implementation, this is where we would save the actual PyTorch model
            # For now, we'll create a placeholder file and update the model path
            with open(output_path, 'w') as f:
                f.write(f"Placeholder for {model_id} saved at {datetime.now().isoformat()}")
            
            file_size = os.path.getsize(output_path)
            
            model_file = TrainedModelFile(
                fileId=f"file-{model_id}",
                fileName=os.path.basename(output_path),
                filePath=output_path,
                fileSize=file_size,
                modelFormat=".pth",
                creationDate=datetime.now(),
                description=f"Saved model for {model_id}"
            )
            
            self.model_files[model_id] = model_file
            
            # Update the model's path
            model.modelPath = output_path
            
            return model_file
        except Exception as e:
            raise RuntimeError(f"Failed to save model {model_id} to {output_path}: {str(e)}")
    
    def list_models(self) -> Dict[str, GikyakawaModel]:
        """List all created models"""
        return self.models.copy()
    
    def delete_model(self, model_id: str) -> bool:
        """Delete a model by ID"""
        if not model_id or not isinstance(model_id, str):
            raise ValueError("Model ID must be a non-empty string")
        
        if model_id in self.models:
            del self.models[model_id]
            self.model_files.pop(model_id, None)
            return True
        return False