"""
File-based storage for model configurations
"""
import json
import os
from typing import Dict, Any, Optional
from datetime import datetime


class ModelStorage:
    """
    Handles file-based storage for model configurations and metadata
    """
    
    def __init__(self, storage_dir: str = "./models"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
    
    def save_model_config(self, model_id: str, config: Dict[str, Any]) -> str:
        """
        Save model configuration to a JSON file
        
        Args:
            model_id: Unique identifier for the model
            config: Configuration dictionary to save
            
        Returns:
            Path to the saved configuration file
        """
        config_path = os.path.join(self.storage_dir, f"{model_id}_config.json")
        
        config_with_metadata = {
            "model_id": model_id,
            "saved_at": datetime.now().isoformat(),
            "config": config
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_with_metadata, f, indent=2, ensure_ascii=False)
        
        return config_path
    
    def load_model_config(self, model_id: str) -> Optional[Dict[str, Any]]:
        """
        Load model configuration from a JSON file
        
        Args:
            model_id: Unique identifier for the model
            
        Returns:
            Configuration dictionary if found, None otherwise
        """
        config_path = os.path.join(self.storage_dir, f"{model_id}_config.json")
        
        if not os.path.exists(config_path):
            return None
        
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("config")
    
    def save_model_metadata(self, model_id: str, metadata: Dict[str, Any]) -> str:
        """
        Save model metadata to a JSON file
        
        Args:
            model_id: Unique identifier for the model
            metadata: Metadata dictionary to save
            
        Returns:
            Path to the saved metadata file
        """
        metadata_path = os.path.join(self.storage_dir, f"{model_id}_metadata.json")
        
        metadata_with_timestamp = {
            "model_id": model_id,
            "updated_at": datetime.now().isoformat(),
            "metadata": metadata
        }
        
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata_with_timestamp, f, indent=2, ensure_ascii=False)
        
        return metadata_path
    
    def load_model_metadata(self, model_id: str) -> Optional[Dict[str, Any]]:
        """
        Load model metadata from a JSON file
        
        Args:
            model_id: Unique identifier for the model
            
        Returns:
            Metadata dictionary if found, None otherwise
        """
        metadata_path = os.path.join(self.storage_dir, f"{model_id}_metadata.json")
        
        if not os.path.exists(metadata_path):
            return None
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("metadata")
    
    def model_exists(self, model_id: str) -> bool:
        """
        Check if a model configuration exists
        
        Args:
            model_id: Unique identifier for the model
            
        Returns:
            True if model exists, False otherwise
        """
        config_path = os.path.join(self.storage_dir, f"{model_id}_config.json")
        return os.path.exists(config_path)
    
    def list_models(self) -> list:
        """
        List all available models in storage
        
        Returns:
            List of model IDs
        """
        model_files = [f for f in os.listdir(self.storage_dir) 
                      if f.endswith('_config.json')]
        
        model_ids = []
        for file in model_files:
            model_id = file.replace('_config.json', '')
            if f"{model_id}_metadata.json" in os.listdir(self.storage_dir):
                model_ids.append(model_id)
        
        return model_ids


def get_model_storage(storage_dir: str = "./models") -> ModelStorage:
    """
    Factory function to get a model storage instance
    """
    return ModelStorage(storage_dir)