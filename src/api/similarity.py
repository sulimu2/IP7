"""
API Layer: Similarity Matching Endpoints
Handles similarity calculations between images and trained models
"""
from flask import Blueprint, request, jsonify
import uuid
from datetime import datetime
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from ..services.similarity_service import SimilarityService
from ..services.training_service import TrainingService

# Create the blueprint for similarity API
similarity_bp = Blueprint('similarity', __name__)

# Service instances (these should ideally be shared across the application)
model_service = ModelManagementService()
preprocessing_service = PreprocessingService()
similarity_service = SimilarityService(model_service, preprocessing_service)
training_service = TrainingService(model_service, preprocessing_service)


@similarity_bp.route('/api/similarity-check', methods=['POST'])
def similarity_check():
    """Calculate similarity scores between input images and the trained Gikyakawa model features"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['modelId', 'imagePaths']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': 'MISSING_FIELD',
                    'message': f'Missing required field: {field}'
                }), 400
        
        model_id = data['modelId']
        image_paths = data['imagePaths']
        threshold = data.get('threshold', 0.7)  # Default threshold
        
        # Validate values
        if len(image_paths) <= 0:
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'At least one image path is required',
                'details': {
                    'imagePathCount': len(image_paths)
                }
            }), 400
        
        if len(image_paths) > 100:
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'Maximum 100 images per request',
                'details': {
                    'imagePathCount': len(image_paths),
                    'maxAllowed': 100
                }
            }), 400
        
        if not (0.0 <= threshold <= 1.0):
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'Threshold must be between 0.0 and 1.0',
                'details': {
                    'threshold': threshold
                }
            }), 400
        
        # Verify that the model exists
        model = model_service.get_model(model_id)
        if not model:
            return jsonify({
                'error': 'MODEL_NOT_FOUND',
                'message': f'Model with ID {model_id} not found',
                'details': {
                    'modelId': model_id
                }
            }), 404
        
        # Validate that all image paths exist (if they're local files)
        import os
        for path in image_paths:
            if not (path.startswith('http') or path.startswith('https')) and not os.path.exists(path):
                return jsonify({
                    'error': 'INVALID_INPUT',
                    'message': f'Image path does not exist: {path}',
                    'details': {
                        'invalidPath': path
                    }
                }), 400
        
        # Calculate similarity scores
        results = similarity_service.calculate_similarity(
            model_id=model_id,
            image_paths=image_paths,
            threshold=threshold
        )
        
        # Format results
        formatted_results = []
        for result in results:
            formatted_results.append({
                'imagePath': result.inputImage,
                'similarityScore': result.similarityScore,
                'classification': result.classification,
                'confidence': result.confidence
            })
        
        return jsonify({
            'requestId': f'sim-{uuid.uuid4()}',
            'modelId': model_id,
            'results': formatted_results,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': 'INVALID_INPUT',
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'error': 'INTERNAL_ERROR',
            'message': str(e)
        }), 500