"""
CLI Layer: Similarity Commands
Handles similarity checking operations
"""
import argparse
import sys
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from ..services.similarity_service import SimilarityService
from ..services.training_service import TrainingService
from typing import List


def similarity_check_command(similarity_service: SimilarityService):
    """Check similarity of images against a trained model"""
    parser = argparse.ArgumentParser(description="Check image similarity against trained model")
    parser.add_argument("--model-id", required=True, help="ID of the trained model to use")
    parser.add_argument("--image-paths", required=True, nargs="+", 
                       help="Paths to images to check for similarity")
    parser.add_argument("--threshold", type=float, default=0.7, 
                       help="Similarity threshold (default: 0.7)")
    
    args = parser.parse_args()
    
    try:
        print(f"Checking similarity against model: {args.model_id}")
        print(f"  Images to check: {len(args.image_paths)}")
        print(f"  Threshold: {args.threshold}")
        
        # Calculate similarity
        results = similarity_service.calculate_similarity(
            model_id=args.model_id,
            image_paths=args.image_paths,
            threshold=args.threshold
        )
        
        print("\nResults:")
        print("-" * 70)
        for result in results:
            status = "✓ Gikyakawa-like" if result.classification == "Gikyakawa-like" else "✗ Not Gikyakawa-like"
            print(f"  {status} | Score: {result.similarityScore:.3f} | Confidence: {result.confidence:.3f} | {result.inputImage}")
        
        # Summary
        gikyakawa_count = sum(1 for r in results if r.classification == "Gikyakawa-like")
        print(f"\nSummary: {gikyakawa_count} of {len(results)} images classified as Gikyakawa-like")
        
    except ValueError as e:
        print(f"Error during similarity check: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error during similarity check: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point for similarity commands"""
    parser = argparse.ArgumentParser(description="Gikyakawa similarity CLI")
    parser.add_argument("--model-id", required=True, help="ID of the trained model to use")
    parser.add_argument("--image-paths", required=True, nargs="+", 
                       help="Paths to images to check for similarity")
    parser.add_argument("--threshold", type=float, default=0.7, 
                       help="Similarity threshold (default: 0.7)")
    
    args = parser.parse_args()
    
    # Create service instances
    model_service = ModelManagementService()
    preprocessing_service = PreprocessingService()
    similarity_service = SimilarityService(model_service, preprocessing_service)
    training_service = TrainingService(model_service, preprocessing_service)
    
    similarity_check_command(similarity_service)


if __name__ == "__main__":
    main()