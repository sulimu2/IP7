# User Guide: Gikyakawa Image Feature Learning System

## Overview
The Gikyakawa Image Feature Learning System is a specialized machine learning application designed to train custom models for identifying and filtering images containing Gikyakawa characters. This system uses transfer learning and data augmentation to create accurate models even with a limited dataset of 200 reference images.

## Prerequisites
- Python 3.11 or higher
- PyTorch with MPS support (for M4 chip optimization)
- 200 reference images of Gikyakawa content
- At least 8GB available storage for model files
- macOS with M4 chip (for MPS acceleration)

## Installation

1. Clone or download the project repository
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure PyTorch is installed with MPS support (for M4 chip):
   ```bash
   pip install torch torchvision torchaudio
   ```

## Quick Start

### Using the Command Line Interface (CLI)

#### 1. Create a new model
```bash
python -m src.cli.model_commands create --model-id "gikyakawa-model-v1" --name "Gikyakawa Feature Extractor v1" --description "Trained on 200 reference Gikyakawa images" --architecture "resnet18"
```

#### 2. Train the model
```bash
python -m src.cli.training_commands --model-id "gikyakawa-model-v1" --reference-images "/path/to/image1.jpg" "/path/to/image2.jpg" ... --epochs 50 --batch-size 32 --output-path "./models/gikyakawa-model-v1.pth"
```

#### 3. Check similarity of new images
```bash
python -m src.cli.similarity_commands --model-id "gikyakawa-model-v1" --image-paths "/path/to/test-image1.jpg" "/path/to/test-image2.png" --threshold 0.7
```

### Using the HTTP API

#### 1. Start the API server
```bash
python -m src.main  # Assuming you have a main application file
```

#### 2. Create a model (using curl)
```bash
curl -X POST http://localhost:8000/api/models \
  -H "Content-Type: application/json" \
  -d '{
    "modelId": "gikyakawa-model-v1",
    "name": "Gikyakawa Feature Extractor v1",
    "description": "Trained on 200 reference Gikyakawa images",
    "architecture": "ResNet18"
  }'
```

#### 3. Train the model
```bash
curl -X POST http://localhost:8000/api/train-model \
  -H "Content-Type: application/json" \
  -d '{
    "referenceImagePaths": [
      "/path/to/reference-images/img1.jpg",
      "/path/to/reference-images/img2.jpg"
      // ... add all 200 image paths
    ],
    "modelId": "gikyakawa-model-v1",
    "epochs": 50,
    "batchSize": 32,
    "outputPath": "./models/gikyakawa-model-v1.pth"
  }'
```

#### 4. Check similarity
```bash
curl -X POST http://localhost:8000/api/similarity-check \
  -H "Content-Type: application/json" \
  -d '{
    "modelId": "gikyakawa-model-v1",
    "imagePaths": [
      "/path/to/test-image1.jpg",
      "/path/to/test-image2.png"
    ],
    "threshold": 0.7
  }'
```

## Configuration

The system behavior can be adjusted through the `src/config.py` file:
- `MODEL_DEFAULT_ARCHITECTURE`: Default neural network architecture (ResNet18)
- `MODEL_DEFAULT_THRESHOLD`: Default similarity threshold (0.7)
- `MODEL_TRAINING_EPOCHS`: Default number of training epochs (50)
- `MODEL_BATCH_SIZE`: Default batch size for training (32)
- `MPS_ENABLED`: Enable Metal Performance Shaders on M4 chips (True)

## Performance Optimization

### M4 Chip Optimization
The system automatically detects and utilizes Metal Performance Shaders (MPS) on M4 chips for accelerated training and inference. Ensure PyTorch is installed with MPS support.

### Data Augmentation
The system uses data augmentation techniques to prevent overfitting with the limited dataset of 200 images. This includes:
- Horizontal flipping
- Random brightness and contrast adjustment
- Color space transformations
- Rotation and geometric distortions

### Early Stopping
The training process includes early stopping to prevent overfitting by monitoring validation loss and stopping training when improvements plateau.

## Understanding Results

The similarity matching results include:
- `similarityScore`: A value between 0.0 and 1.0 indicating how similar the image is to Gikyakawa content
- `classification`: "Gikyakawa-like" if score ≥ threshold, "Not Gikyakawa-like" otherwise
- `confidence`: A measure of how confident the classification is

## Troubleshooting

### Model Training Issues
- If training fails due to memory issues, reduce the batch size
- If overfitting occurs, increase the number of validation samples or add more data augmentation

### API Connection Issues
- Ensure the API server is running before making requests
- Check that the port is not blocked by firewall settings

### Performance Issues
- Ensure MPS is enabled and PyTorch is properly installed for your M4 chip
- Verify that your reference images are properly formatted and accessible

## Advanced Usage

### Custom Thresholds
Adjust the similarity threshold to change sensitivity:
- Lower thresholds (e.g., 0.5) will identify more potential matches but may have more false positives
- Higher thresholds (e.g., 0.9) will be more selective but may miss valid matches

### Model Persistence
After training, models can be saved and loaded for later use:
- Use the save endpoint to store trained models
- The model management endpoints help with loading and managing multiple models

## Limitations

- Performance may vary based on the quality and diversity of reference images
- The model's accuracy is limited by the size of the training dataset (200 images)
- Results may be affected by image quality, angle, lighting, and other factors

## Support

For additional help or to report issues, please contact the development team or check the project's documentation.