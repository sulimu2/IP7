"""
CLI Layer: Model Commands
Handles model initialization and saving/loading operations
"""
import argparse
import sys
import json
from ..services.model_management_service import ModelManagementService
from typing import Optional


def create_model_command(model_service: ModelManagementService):
    """Create a new model for training"""
    parser = argparse.ArgumentParser(description="Create a new Gikyakawa model")
    parser.add_argument("--model-id", required=True, help="Unique ID for the model")
    parser.add_argument("--name", required=True, help="Name of the model")
    parser.add_argument("--description", required=True, help="Description of the model")
    parser.add_argument("--architecture", default="resnet18", help="Model architecture (default: resnet18)")
    
    args = parser.parse_args()
    
    try:
        model = model_service.create_model(
            model_id=args.model_id,
            name=args.name,
            description=args.description,
            architecture=args.architecture
        )
        
        print(f"Model created successfully:")
        print(f"  ID: {model.modelId}")
        print(f"  Architecture: {model.architecture}")
        print(f"  Created: {model.trainingDate}")
        
    except ValueError as e:
        print(f"Error creating model: {e}", file=sys.stderr)
        sys.exit(1)


def save_model_command(model_service: ModelManagementService):
    """Save a trained model to persistent storage"""
    parser = argparse.ArgumentParser(description="Save a trained model")
    parser.add_argument("--model-id", required=True, help="ID of the model to save")
    parser.add_argument("--output-path", required=True, help="Path to save the model")
    parser.add_argument("--include-optimizer", action="store_true", 
                       help="Include optimizer state in saved model (default: False)")
    
    args = parser.parse_args()
    
    try:
        model_file = model_service.save_model(
            model_id=args.model_id,
            output_path=args.output_path,
            include_optimizer_state=args.include_optimizer
        )
        
        print(f"Model saved successfully:")
        print(f"  File: {model_file.filePath}")
        print(f"  Size: {model_file.fileSize} bytes")
        print(f"  Format: {model_file.modelFormat}")
        
    except ValueError as e:
        print(f"Error saving model: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point for model commands"""
    parser = argparse.ArgumentParser(description="Gikyakawa model management CLI")
    parser.add_argument("command", choices=["create", "save"], help="Model command to execute")
    
    # Parse the command without other args first
    args, _ = parser.parse_known_args()
    
    # Create the service instance
    model_service = ModelManagementService()
    
    if args.command == "create":
        create_model_command(model_service)
    elif args.command == "save":
        save_model_command(model_service)


if __name__ == "__main__":
    main()