"""
API Layer: Model Management Endpoints
Handles model creation, retrieval, and saving
"""
from flask import Blueprint, request, jsonify
from ..services.model_management_service import ModelManagementService
from ..services.preprocessing_service import PreprocessingService
from ..services.similarity_service import SimilarityService
from ..services.training_service import TrainingService

# Create the blueprint for model management API
model_management_bp = Blueprint('model_management', __name__)

# Service instances (in a real app, these would be injected or managed globally)
model_service = ModelManagementService()
preprocessing_service = PreprocessingService()
similarity_service = SimilarityService(model_service, preprocessing_service)
training_service = TrainingService(model_service, preprocessing_service)


@model_management_bp.route('/api/models', methods=['POST'])
def create_model():
    """Create a new model for training"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['modelId', 'name', 'description', 'architecture']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': 'MISSING_FIELD',
                    'message': f'Missing required field: {field}'
                }), 400
        
        model_id = data['modelId']
        name = data['name']
        description = data['description']
        architecture = data['architecture']
        parameters = data.get('parameters', {})
        
        # Create the model
        model = model_service.create_model(
            model_id=model_id,
            name=name,
            description=description,
            architecture=architecture,
            parameters=parameters
        )
        
        return jsonify({
            'modelId': model.modelId,
            'status': 'created',
            'createdAt': model.trainingDate.isoformat(),
            'parameters': model.metadata.get('parameters', {})
        }), 201
        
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


@model_management_bp.route('/api/models/<model_id>', methods=['GET'])
def get_model(model_id):
    """Retrieve information about a specific model"""
    try:
        model = model_service.get_model(model_id)
        
        if not model:
            return jsonify({
                'error': 'MODEL_NOT_FOUND',
                'message': f'Model with ID {model_id} not found',
                'details': {
                    'modelId': model_id
                }
            }), 404
        
        return jsonify({
            'modelId': model.modelId,
            'name': model.metadata.get('name', ''),
            'description': model.metadata.get('description', ''),
            'architecture': model.architecture,
            'status': 'created',  # In a real implementation, this would reflect actual model status
            'trainingDate': model.trainingDate.isoformat(),
            'referenceImageCount': model.referenceImageCount,
            'accuracyThreshold': model.accuracyThreshold,
            'modelPath': model.modelPath
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'INTERNAL_ERROR',
            'message': str(e)
        }), 500


@model_management_bp.route('/api/models/<model_id>/save', methods=['POST'])
def save_model(model_id):
    """Save a trained model to persistent storage"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'outputPath' not in data:
            return jsonify({
                'error': 'MISSING_FIELD',
                'message': 'Missing required field: outputPath'
            }), 400
        
        output_path = data['outputPath']
        include_optimizer_state = data.get('includeOptimizerState', False)
        
        # Save the model
        model_file = model_service.save_model(
            model_id=model_id,
            output_path=output_path,
            include_optimizer_state=include_optimizer_state
        )
        
        return jsonify({
            'modelId': model_file.fileId,
            'status': 'saved',
            'filePath': model_file.filePath,
            'savedAt': model_file.creationDate.isoformat()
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