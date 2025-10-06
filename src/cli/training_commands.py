"""
CLI Layer: Training Commands
Handles model training operations
"""
import argparse
import sys
import json
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from ..services.similarity_service import SimilarityService
from ..services.training_service import TrainingService
from typing import List


def train_model_command(training_service: TrainingService, model_service: ModelManagementService):
    """Train a Gikyakawa model with provided reference images"""
    parser = argparse.ArgumentParser(description="Train a Gikyakawa model")
    parser.add_argument("--reference-images", required=True, nargs="+", 
                       help="Paths to reference images for training")
    parser.add_argument("--model-id", required=True, help="ID of the model to train")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs (default: 50)")
    parser.add_argument("--batch-size", type=int, default=32, help="Training batch size (default: 32)")
    parser.add_argument("--learning-rate", type=float, default=0.001, 
                       help="Learning rate for training (default: 0.001)")
    parser.add_argument("--output-path", required=True, 
                       help="Path to save the trained model")
    
    args = parser.parse_args()
    
    try:
        # Verify that the model exists
        model = model_service.get_model(args.model_id)
        if not model:
            print(f"Error: Model with ID {args.model_id} not found", file=sys.stderr)
            sys.exit(1)
        
        # Create a reference image set
        reference_set = training_service.create_reference_image_set(
            image_paths=args.reference_images
        )
        
        print(f"Starting training for model: {args.model_id}")
        print(f"  Reference images: {len(args.reference_images)}")
        print(f"  Epochs: {args.epochs}")
        print(f"  Batch size: {args.batch_size}")
        print(f"  Learning rate: {args.learning_rate}")
        
        # Train the model
        trained_model = training_service.train_model(
            reference_image_set=reference_set,
            model_id=args.model_id,
            epochs=args.epochs,
            batch_size=args.batch_size,
            learning_rate=args.learning_rate
        )
        
        print(f"Training completed successfully:")
        print(f"  Model: {trained_model.modelId}")
        print(f"  Architecture: {trained_model.architecture}")
        print(f"  Reference images used: {trained_model.referenceImageCount}")
        print(f"  Model saved to: {trained_model.modelPath}")
        
    except ValueError as e:
        print(f"Error during training: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error during training: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point for training commands"""
    parser = argparse.ArgumentParser(description="Gikyakawa training CLI")
    parser.add_argument("--reference-images", required=True, nargs="+", 
                       help="Paths to reference images for training")
    parser.add_argument("--model-id", required=True, help="ID of the model to train")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs (default: 50)")
    parser.add_argument("--batch-size", type=int, default=32, help="Training batch size (default: 32)")
    parser.add_argument("--learning-rate", type=float, default=0.001, 
                       help="Learning rate for training (default: 0.001)")
    parser.add_argument("--output-path", required=True, 
                       help="Path to save the trained model")
    
    args = parser.parse_args()
    
    # Create service instances
    model_service = ModelManagementService()
    preprocessing_service = PreprocessingService()
    training_service = TrainingService(model_service, preprocessing_service)
    
    train_model_command(training_service, model_service)


if __name__ == "__main__":
    main()