# Contract: Model Training API

## Endpoint: POST /api/train-model

### Description
Initiates the training process for a specialized Gikyakawa feature extraction model using provided reference images.

### Request
```
POST /api/train-model
Content-Type: application/json
```

**Request Body**:
```json
{
  "referenceImagePaths": [
    "/path/to/image1.jpg",
    "/path/to/image2.png",
    "... (200 total images)"
  ],
  "modelId": "gikyakawa-model-v1",
  "epochs": 50,
  "batchSize": 32,
  "learningRate": 0.001,
  "validationSplit": 0.2,
  "outputPath": "/path/to/save/model.pth"
}
```

### Response
**Success (202 Accepted)**:
```json
{
  "trainingId": "train-12345",
  "status": "started",
  "modelId": "gikyakawa-model-v1",
  "estimatedCompletion": "2025-10-06T15:30:00Z"
}
```

**Validation Error (400 Bad Request)**:
```json
{
  "error": "INVALID_INPUT",
  "message": "Reference image count must be exactly 200, got 150",
  "details": {
    "referenceImageCount": {
      "expected": 200,
      "actual": 150
    }
  }
}
```

### Validations
- Reference image count must be between 50 and 500 (with 200 as recommended)
- All image paths must exist and be accessible
- Model ID must be unique or not exist
- Epochs must be between 1 and 1000
- Batch size must be between 1 and 128
- Learning rate must be between 0.00001 and 0.1