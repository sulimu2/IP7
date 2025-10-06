"""
Service: Model Training Service with MPS Optimization
Handles the model training process with M4 chip optimization
"""
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import copy
from ..models.gikyakawa_model import GikyakawaModel
from ..models.reference_image_set import ReferenceImageSet
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from ..config import MODEL_DEFAULT_ARCHITECTURE, MPS_ENABLED, TRAINING_DEFAULT_EPOCHS, TRAINING_DEFAULT_BATCH_SIZE
import torchvision.models as models
import uuid
from ..lib.logging import get_training_logger
from ..lib.early_stopping import EarlyStopping


class CustomImageDataset(Dataset):
    """Custom dataset for loading images for training"""
    def __init__(self, image_paths: List[str], preprocessing_service: PreprocessingService, augment: bool = True):
        self.image_paths = image_paths
        self.preprocessing_service = preprocessing_service
        self.augment = augment

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        # Load and preprocess the image
        image_tensor = self.preprocessing_service.preprocess_image_from_path(image_path, augment=self.augment)
        # For this implementation, we'll return the image with a dummy label
        # In a real implementation, we would have actual labels
        return image_tensor, torch.tensor(0)  # Dummy label


class TrainingService:
    def __init__(self, model_service: ModelManagementService, 
                 preprocessing_service: PreprocessingService):
        self.model_service = model_service
        self.preprocessing_service = preprocessing_service
        
        # Use the MPS backend for M4 chip optimization
        self.device = get_device()
        print(f"Using device: {self.device}")
    
    def train_model(self, reference_image_set: ReferenceImageSet, model_id: str, 
                    epochs: int = TRAINING_DEFAULT_EPOCHS, 
                    batch_size: int = TRAINING_DEFAULT_BATCH_SIZE,
                    learning_rate: float = 0.001, 
                    validation_split: float = 0.2) -> GikyakawaModel:
        """Train a specialized Gikyakawa feature extraction model"""
        
        # Get the model to update
        model_obj = self.model_service.get_model(model_id)
        if not model_obj:
            raise ValueError(f"Model with ID {model_id} not found")
        
        # Create datasets
        dataset = CustomImageDataset(
            image_paths=reference_image_set.imagePaths,
            preprocessing_service=self.preprocessing_service,
            augment=True
        )
        
        # Split into train and validation
        dataset_size = len(dataset)
        val_size = int(validation_split * dataset_size)
        train_size = dataset_size - val_size
        
        train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
        
        # Create data loaders
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        
        # Initialize the model architecture (ResNet18 as default)
        if model_obj.architecture.lower() == 'resnet18':
            model = models.resnet18(weights='IMAGENET1K_V1')
            # Modify the final layer for feature extraction
            num_features = model.fc.in_features
            model.fc = nn.Identity()  # Remove the final classification layer for feature extraction
        else:
            raise ValueError(f"Unsupported architecture: {model_obj.architecture}")
        
        model = move_to_device(model)
        
        # Define loss function and optimizer
        # For feature extraction, we might use contrastive loss or triplet loss
        # For this implementation, we'll use a simple approach
        criterion = nn.CosineEmbeddingLoss()
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        
        # Initialize the training logger and early stopping
        logger = get_training_logger()
        early_stopping = EarlyStopping(patience=5, min_delta=0.001, 
                                      checkpoint_path=model_obj.modelPath)
        
        # Training loop with checkpointing, logging, and early stopping
        model.train()
        best_val_loss = float('inf')
        best_model_wts = copy.deepcopy(model.state_dict())
        
        print(f"Starting training for {epochs} epochs...")
        for epoch in range(epochs):
            running_loss = 0.0
            for i, (inputs, labels) in enumerate(train_loader):
                inputs = move_to_device(inputs)
                
                # Forward pass
                outputs = model(inputs)
                
                # Create dummy targets for loss calculation
                # In a real implementation, we would have actual target features
                targets = move_to_device(torch.ones(inputs.size(0)))
                
                # Calculate loss (simplified for this example)
                # In reality, this would be a more complex loss function for feature similarity
                loss = torch.mean(torch.sum((outputs - outputs.mean(dim=0)) ** 2, dim=1))
                
                # Backward pass and optimization
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                running_loss += loss.item()
                
                # Log batch metrics
                if i % 10 == 9:  # Log every 10 batches
                    logger.log_batch(epoch+1, i+1, len(train_loader), loss.item())
            
            epoch_loss = running_loss / len(train_loader)
            print(f'Epoch [{epoch+1}/{epochs}] Average Loss: {epoch_loss:.4f}')
            
            # Validation phase
            model.eval()
            val_loss = 0.0
            with torch.no_grad():
                for inputs, labels in val_loader:
                    inputs = move_to_device(inputs)
                    outputs = model(inputs)
                    
                    # Calculate validation loss
                    v_loss = torch.mean(torch.sum((outputs - outputs.mean(dim=0)) ** 2, dim=1))
                    val_loss += v_loss.item()
            
            val_loss /= len(val_loader)
            logger.log_epoch(epoch+1, epochs, epoch_loss, val_loss)
            print(f'Validation Loss: {val_loss:.4f}')
            
            # Checkpointing: save the best model via early stopping mechanism
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                best_model_wts = copy.deepcopy(model.state_dict())
                logger.log_checkpoint(epoch+1, val_loss, is_best=True)
                print(f'New best model found at epoch {epoch+1}, saving weights...')
            
            model.train()
            
            # Early stopping check
            if early_stopping(val_loss, model):
                logger.log_early_stopping(epoch+1, "No improvement in validation loss")
                print(f'Early stopping triggered at epoch {epoch+1}')
                break
        
        # Load the best weights
        model.load_state_dict(best_model_wts)
        
        # Close the logger
        logger.close()
        
        # Update the model object with training info
        model_obj.trainingDate = datetime.now()
        model_obj.referenceImageCount = reference_image_set.totalImages
        
        # In a real implementation, we would save the trained model
        # Save the trained model weights
        model_path = model_obj.modelPath
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        torch.save(model.state_dict(), model_path)
        
        return model_obj
    
    def create_reference_image_set(self, image_paths: List[str], set_id: str = None) -> ReferenceImageSet:
        """Create a reference image set from image paths"""
        # Validation
        if not image_paths:
            raise ValueError("Image paths list cannot be empty")
        
        if not all(isinstance(path, str) for path in image_paths):
            raise ValueError("All image paths must be strings")
        
        if any(not path for path in image_paths):
            raise ValueError("Image paths cannot be empty strings")
        
        if not set_id:
            set_id = f"ref-set-{uuid.uuid4()}"
        
        if not isinstance(set_id, str) or not set_id:
            raise ValueError("Set ID must be a non-empty string")
        
        ref_set = ReferenceImageSet(
            setId=set_id,
            imagePaths=image_paths,
            totalImages=len(image_paths),
            creationDate=datetime.now(),
            preprocessingParams={
                "resize": [224, 224],
                "normalize": {
                    "mean": [0.485, 0.456, 0.406],
                    "std": [0.229, 0.224, 0.225]
                }
            }
        )
        
        return ref_set