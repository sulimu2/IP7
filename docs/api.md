# API Documentation: Gikyakawa Image Feature Learning System

## Overview
This document describes the API endpoints for the Gikyakawa Image Feature Learning and Filtering System. The system allows users to train specialized models for Gikyakawa image recognition and perform similarity matching on new images.

## Base URL
All endpoints are relative to `http://localhost:8000` (default) or as configured in the application settings.

## Authentication
Currently, the API does not require authentication for development purposes. In production, authentication would be implemented as appropriate.

## Endpoints

### Model Management

#### POST /api/models
Create a new model for training.

**Request:**
- Headers: `Content-Type: application/json`
- Body:
```json
{
  "modelId": "string",
  "name": "string",
  "description": "string",
  "architecture": "string",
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

**Response:**
- Status: `201 Created`
- Body:
```json
{
  "modelId": "string",
  "status": "created",
  "createdAt": "ISO8601 datetime string",
  "parameters": "parameters object as provided"
}
```

#### GET /api/models/{modelId}
Retrieve information about a specific model.

**Parameters:**
- `{modelId}`: The ID of the model to retrieve

**Response:**
- Status: `200 OK`
- Body:
```json
{
  "modelId": "string",
  "name": "string",
  "description": "string",
  "architecture": "string",
  "status": "string",
  "trainingDate": "ISO8601 datetime string",
  "referenceImageCount": "integer",
  "accuracyThreshold": "float",
  "modelPath": "string"
}
```

#### POST /api/models/{modelId}/save
Save a trained model to persistent storage.

**Parameters:**
- `{modelId}`: The ID of the model to save

**Request:**
- Headers: `Content-Type: application/json`
- Body:
```json
{
  "outputPath": "string",
  "includeOptimizerState": "boolean (default: false)"
}
```

**Response:**
- Status: `200 OK`
- Body:
```json
{
  "modelId": "string",
  "status": "saved",
  "filePath": "string",
  "savedAt": "ISO8601 datetime string"
}
```

### Training

#### POST /api/train-model
Initiate the training process for a specialized Gikyakawa feature extraction model.

**Request:**
- Headers: `Content-Type: application/json`
- Body:
```json
{
  "referenceImagePaths": ["string", ...],
  "modelId": "string",
  "epochs": "integer",
  "batchSize": "integer",
  "learningRate": "float (default: 0.001)",
  "validationSplit": "float (default: 0.2)",
  "outputPath": "string"
}
```

**Response:**
- Status: `202 Accepted`
- Body:
```json
{
  "trainingId": "string",
  "status": "started",
  "modelId": "string",
  "estimatedCompletion": "ISO8601 datetime string"
}
```

### Similarity Matching

#### POST /api/similarity-check
Calculate similarity scores between input images and the trained Gikyakawa model features.

**Request:**
- Headers: `Content-Type: application/json`
- Body:
```json
{
  "modelId": "string",
  "imagePaths": ["string", ...],
  "threshold": "float (default: 0.7)"
}
```

**Response:**
- Status: `200 OK`
- Body:
```json
{
  "requestId": "string",
  "modelId": "string",
  "results": [
    {
      "imagePath": "string",
      "similarityScore": "float",
      "classification": "string (Gikyakawa-like or Not Gikyakawa-like)",
      "confidence": "float"
    }
  ],
  "timestamp": "ISO8601 datetime string"
}
```

## Error Responses

All endpoints may return the following error responses:

- `400 Bad Request`: Invalid request parameters or body
- `404 Not Found`: Requested resource not found
- `500 Internal Server Error`: Server-side error occurred

**Error Response Format:**
```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable error message",
  "details": {
    "field": "value"
  }
}
```

## Data Types

- `string`: A sequence of characters
- `integer`: A whole number
- `float`: A number with decimal places
- `boolean`: true or false
- `ISO8601 datetime string`: Date and time in ISO 8601 format