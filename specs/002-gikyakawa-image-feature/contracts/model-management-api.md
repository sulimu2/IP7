# Contract: Model Management API

## Endpoint: POST /api/models

### Description
Creates a new model record and prepares for training.

### Request
```
POST /api/models
Content-Type: application/json
```

**Request Body**:
```json
{
  "modelId": "gikyakawa-model-v1",
  "name": "Gikyakawa Feature Extractor v1",
  "description": "Trained on 200 reference Gikyakawa images",
  "architecture": "ResNet18",
  "parameters": {
    "inputSize": [3, 224, 224],
    "preprocessing": {
      "resize": [224, 224],
      "normalize": {
        "mean": [0.485, 0.456, 0.406],
        "std": [0.229, 0.224, 0.225]
      }
    }
  }
}
```

### Response
**Success (201 Created)**:
```json
{
  "modelId": "gikyakawa-model-v1",
  "status": "created",
  "createdAt": "2025-10-06T14:22:00Z",
  "parameters": {
    "inputSize": [3, 224, 224],
    "preprocessing": {
      "resize": [224, 224],
      "normalize": {
        "mean": [0.485, 0.456, 0.406],
        "std": [0.229, 0.224, 0.225]
      }
    }
  }
}
```

---

## Endpoint: GET /api/models/{modelId}

### Description
Retrieves information about a specific model.

### Response
**Success (200 OK)**:
```json
{
  "modelId": "gikyakawa-model-v1",
  "name": "Gikyakawa Feature Extractor v1",
  "description": "Trained on 200 reference Gikyakawa images",
  "architecture": "ResNet18",
  "status": "trained",
  "trainingDate": "2025-10-06T12:00:00Z",
  "referenceImageCount": 200,
  "accuracyThreshold": 0.7,
  "modelPath": "/models/gikyakawa-model-v1.pth"
}
```

---

## Endpoint: POST /api/models/{modelId}/save

### Description
Saves a trained model to persistent storage.

### Request
```
POST /api/models/{modelId}/save
Content-Type: application/json
```

**Request Body**:
```json
{
  "outputPath": "/path/to/save/gikyakawa-model-v1.pth",
  "includeOptimizerState": false
}
```

### Response
**Success (200 OK)**:
```json
{
  "modelId": "gikyakawa-model-v1",
  "status": "saved",
  "filePath": "/path/to/save/gikyakawa-model-v1.pth",
  "savedAt": "2025-10-06T15:30:00Z"
}
```