# Data Model: Gikyakawa Image Feature Learning System

## Entities

### GikyakawaModel
- **Description**: A trained feature extraction model that captures Gikyakawa-specific visual characteristics
- **Attributes**:
  - modelId: String (unique identifier for the model)
  - modelPath: String (file path to saved model weights)
  - architecture: String (model architecture, e.g., ResNet18)
  - trainingDate: DateTime (when the model was trained)
  - referenceImageCount: Integer (number of reference images used, expected 200)
  - accuracyThreshold: Float (similarity threshold for classification, default 0.7)
  - metadata: JSON (training parameters, performance metrics)

### ReferenceImageSet
- **Description**: A collection of 200 images used to train the specialized model
- **Attributes**:
  - setId: String (unique identifier for the reference set)
  - imagePaths: Array<String> (list of file paths to reference images)
  - totalImages: Integer (count of images in the set, should be 200)
  - creationDate: DateTime (when the set was created/uploaded)
  - preprocessingParams: JSON (parameters used for image preprocessing)

### ImageSimilarityResult
- **Description**: The output of similarity matching process
- **Attributes**:
  - resultId: String (unique identifier for the result)
  - inputImage: String (path to the image being analyzed)
  - similarityScore: Float (calculated similarity score between 0.0 and 1.0)
  - classification: String ("Gikyakawa-like" or "Not Gikyakawa-like")
  - confidence: Float (confidence level in the classification)
  - processedDate: DateTime (when the similarity was calculated)
  - modelUsed: String (ID of the model used for comparison)

### TrainedModelFile
- **Description**: A persisted model object that can be loaded for future similarity matching operations
- **Attributes**:
  - fileId: String (unique identifier for the model file)
  - fileName: String (name of the saved model file)
  - filePath: String (full path to the model file)
  - fileSize: Integer (size of the model file in bytes)
  - modelFormat: String (format of the model file, e.g., PyTorch .pth)
  - creationDate: DateTime (when the model was saved)
  - description: String (optional description of the model)

## Relationships
- One ReferenceImageSet is used to train one GikyakawaModel
- One GikyakawaModel can generate many ImageSimilarityResult instances
- One GikyakawaModel corresponds to one TrainedModelFile