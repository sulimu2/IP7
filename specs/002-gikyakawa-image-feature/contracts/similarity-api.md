# Contract: Similarity Matching API

## Endpoint: POST /api/similarity-check

### Description
Calculates similarity scores between input images and the trained Gikyakawa model features.

### Request
```
POST /api/similarity-check
Content-Type: application/json
```

**Request Body**:
```json
{
  "modelId": "gikyakawa-model-v1",
  "imagePaths": [
    "/path/to/test-image1.jpg",
    "/path/to/test-image2.png"
  ],
  "threshold": 0.7
}
```

### Response
**Success (200 OK)**:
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

**Model Not Found Error (404 Not Found)**:
```json
{
  "error": "MODEL_NOT_FOUND",
  "message": "Model with ID gikyakawa-model-v1 not found",
  "details": {
    "modelId": "gikyakawa-model-v1"
  }
}
```

### Validations
- Model ID must exist and be loaded
- Image paths must exist and be accessible
- Threshold must be between 0.0 and 1.0
- Maximum 100 images per request