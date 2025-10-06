"""
API Layer: Training Endpoints
Handles model training processes
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from ..services.similarity_service import SimilarityService
from ..services.training_service import TrainingService
from ..lib.dataset import load_image_paths_from_directory

# Create the blueprint for training API
training_bp = Blueprint('training', __name__)

# Service instances (these should ideally be shared across the application)
model_service = ModelManagementService()
preprocessing_service = PreprocessingService()
similarity_service = SimilarityService(model_service, preprocessing_service)
training_service = TrainingService(model_service, preprocessing_service)


@training_bp.route('/api/train-model', methods=['POST'])
def train_model():
    """Initiate the training process for a specialized Gikyakawa feature extraction model"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['referenceImagePaths', 'modelId', 'epochs', 'batchSize', 'outputPath']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': 'MISSING_FIELD',
                    'message': f'Missing required field: {field}'
                }), 400
        
        reference_image_paths = data['referenceImagePaths']
        model_id = data['modelId']
        epochs = data['epochs']
        batch_size = data['batchSize']
        learning_rate = data.get('learningRate', 0.001)
        validation_split = data.get('validationSplit', 0.2)
        output_path = data['outputPath']
        
        # Validate values
        if len(reference_image_paths) < 1:
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'At least one reference image path is required',
                'details': {
                    'referenceImageCount': len(reference_image_paths),
                    'requiredMinCount': 1
                }
            }), 400
        
        if epochs <= 0 or epochs > 1000:
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'Epochs must be between 1 and 1000',
                'details': {
                    'epochs': epochs
                }
            }), 400
        
        if batch_size <= 0 or batch_size > 128:
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'Batch size must be between 1 and 128',
                'details': {
                    'batchSize': batch_size
                }
            }), 400
        
        if learning_rate <= 0.00001 or learning_rate > 0.1:
            return jsonify({
                'error': 'INVALID_INPUT',
                'message': 'Learning rate must be between 0.00001 and 0.1',
                'details': {
                    'learningRate': learning_rate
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
        
        # Validate that all image paths exist
        for path in reference_image_paths:
            if not (path.startswith('http') or path.startswith('https')) and not __import__('os').path.exists(path):
                return jsonify({
                    'error': 'INVALID_INPUT',
                    'message': f'Reference image path does not exist: {path}',
                    'details': {
                        'invalidPath': path
                    }
                }), 400
        
        # Create a reference image set
        from ..services.training_service import CustomImageDataset  # Import here to avoid circular dependency
        reference_set = training_service.create_reference_image_set(reference_image_paths)
        
        # In a real implementation, we would start training asynchronously
        # For this implementation, we'll simulate training and return immediately
        trained_model = training_service.train_model(
            reference_image_set=reference_set,
            model_id=model_id,
            epochs=epochs,
            batch_size=batch_size,
            learning_rate=learning_rate,
            validation_split=validation_split
        )
        
        # Return a response indicating the training is complete (in a real system, this would be accepted for async processing)
        return jsonify({
            'trainingId': f'train-{uuid.uuid4()}',
            'status': 'completed',  # In a real async system, this would be 'started'
            'modelId': trained_model.modelId,
            'estimatedCompletion': datetime.now().isoformat()  # In a real system, this would be a future timestamp
        }), 202
        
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