# Quickstart Guide: Gikyakawa Image Feature Learning System

## Overview
This guide walks through the complete workflow for training a Gikyakawa-specific model and using it for image similarity detection.

## Prerequisites
- Python 3.11+
- PyTorch with MPS support (for M4 chip optimization)
- 200 reference Gikyakawa images
- At least 8GB available storage for model files

## Step 1: Prepare Reference Images
1. Collect 200 high-quality images of Gikyakawa content
2. Store them in a single directory: `/path/to/reference-images/`
3. Verify all images are in supported formats (JPEG, PNG, etc.)

## Step 2: Initialize a New Model
```bash
# Create a new model for training
curl -X POST http://localhost:8000/api/models \\
  -H "Content-Type: application/json" \\
  -d '{
    "modelId": "gikyakawa-model-v1",
    "name": "Gikyakawa Feature Extractor v1",
    "description": "Trained on 200 reference Gikyakawa images",
    "architecture": "ResNet18"
  }'
```

Expected response:
```json
{
  "modelId": "gikyakawa-model-v1",
  "status": "created",
  "createdAt": "2025-10-06T14:22:00Z"
}
```

## Step 3: Train the Model
```bash
# Train the model with your reference images
curl -X POST http://localhost:8000/api/train-model \\
  -H "Content-Type: application/json" \\
  -d '{
    "referenceImagePaths": [
      "/path/to/reference-images/img1.jpg",
      "/path/to/reference-images/img2.jpg",
      "... (all 200 image paths)"
    ],
    "modelId": "gikyakawa-model-v1",
    "epochs": 50,
    "batchSize": 32,
    "outputPath": "./models/gikyakawa-model-v1.pth"
  }'
```

Expected response:
```json
{
  "trainingId": "train-12345",
  "status": "started",
  "modelId": "gikyakawa-model-v1",
  "estimatedCompletion": "2025-10-06T15:30:00Z"
}
```

## Step 4: Save the Trained Model
```bash
# Save the trained model for later use
curl -X POST http://localhost:8000/api/models/gikyakawa-model-v1/save \\
  -H "Content-Type: application/json" \\
  -d '{
    "outputPath": "./models/gikyakawa-model-v1.pth"
  }'
```

Expected response:
```json
{
  "modelId": "gikyakawa-model-v1",
  "status": "saved",
  "filePath": "./models/gikyakawa-model-v1.pth",
  "savedAt": "2025-10-06T15:30:00Z"
}
```

## Step 5: Check Image Similarity
```bash
# Test similarity with new images
curl -X POST http://localhost:8000/api/similarity-check \\
  -H "Content-Type: application/json" \\
  -d '{
    "modelId": "gikyakawa-model-v1",
    "imagePaths": [
      "/path/to/test-image1.jpg",
      "/path/to/test-image2.png"
    ],
    "threshold": 0.7
  }'
```

Expected response:
```json
{
  "requestId": "sim-67890",
  "modelId": "gikyakawa-model-v1",
  "results": [
    {
      "imagePath": "/path/to/test-image1.jpg",
      "similarityScore": 0.85,
      "classification": "Gikyakawa-like",
      "confidence": 0.92
    },
    {
      "imagePath": "/path/to/test-image2.png",
      "similarityScore": 0.32,
      "classification": "Not Gikyakawa-like",
      "confidence": 0.87
    }
  ],
  "timestamp": "2025-10-06T14:22:00Z"
}
```

## Validation Steps
1. Confirm that the trained model achieves at least 85% accuracy on validation set
2. Verify that Gikyakawa-like images receive similarity scores above the threshold (0.7)
3. Confirm that non-Gikyakawa images receive similarity scores below the threshold
4. Test that the saved model can be loaded and used for subsequent similarity checks