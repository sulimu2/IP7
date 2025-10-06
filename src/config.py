# Configuration for Gikyakawa Image Feature Learning System

# Model Configuration
MODEL_DEFAULT_ARCHITECTURE = "resnet18"
MODEL_INPUT_SIZE = (3, 224, 224)  # (channels, height, width)
MODEL_DEFAULT_THRESHOLD = 0.7
MODEL_TRAINING_EPOCHS = 50
MODEL_BATCH_SIZE = 32
MODEL_LEARNING_RATE = 0.001

# Image Preprocessing Configuration
PREPROCESSING_RESIZE = (224, 224)
PREPROCESSING_NORMALIZE_MEAN = [0.485, 0.456, 0.406]
PREPROCESSING_NORMALIZE_STD = [0.229, 0.224, 0.225]

# Training Configuration
TRAINING_DEFAULT_EPOCHS = 50
TRAINING_DEFAULT_BATCH_SIZE = 32
TRAINING_DEFAULT_LEARNING_RATE = 0.001
TRAINING_VALIDATION_SPLIT = 0.2
TRAINING_DEFAULT_OUTPUT_PATH = "./models/"

# Similarity Configuration
SIMILARITY_MIN_THRESHOLD = 0.0
SIMILARITY_MAX_THRESHOLD = 1.0
SIMILARITY_DEFAULT_THRESHOLD = 0.7

# File Storage Configuration
STORAGE_MODEL_DIR = "./models/"
STORAGE_REFERENCE_IMAGES_DIR = "./reference_images/"
STORAGE_TEMP_DIR = "./temp/"

# M4/MPS Configuration
MPS_ENABLED = True  # Enable Metal Performance Shaders on M4 chips

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# API Configuration
API_HOST = "localhost"
API_PORT = 8000
API_DEBUG = True