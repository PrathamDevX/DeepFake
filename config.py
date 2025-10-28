# DeepFake Detection System Configuration

# Model Configuration
MODEL_CONFIG = {
    "default_model": "resnet50",
    "supported_models": ["resnet50", "resnet101", "xception", "efficientnet_b0"],
    "image_size": 224,
    "num_classes": 2,
    "pretrained": True
}

# Training Configuration
TRAINING_CONFIG = {
    "batch_size": 32,
    "learning_rate": 1e-4,
    "weight_decay": 1e-5,
    "num_epochs": 50,
    "early_stopping_patience": 10,
    "save_frequency": 10
}

# Face Detection Configuration
FACE_DETECTION_CONFIG = {
    "default_detector": "mtcnn",
    "mtcnn_min_face_size": 20,
    "mtcnn_thresholds": [0.6, 0.7, 0.7],
    "opencv_scale_factor": 1.1,
    "opencv_min_neighbors": 5,
    "face_padding": 0.2
}

# Video Processing Configuration
VIDEO_PROCESSING_CONFIG = {
    "max_frames_per_video": 50,
    "frame_sampling_rate": 5,
    "target_face_size": (224, 224),
    "supported_formats": [".mp4", ".avi", ".mov", ".mkv"]
}

# RL Agent Configuration
RL_CONFIG = {
    "algorithm": "PPO",
    "total_timesteps": 50000,
    "learning_rate": 3e-4,
    "n_steps": 2048,
    "batch_size": 64,
    "max_episode_steps": 10,
    "action_space_bounds": {
        "brightness": [0.5, 1.5],
        "contrast": [0.5, 1.5], 
        "saturation": [0.5, 1.5],
        "hue": [-0.1, 0.1],
        "rotation": [-15, 15],
        "blur": [0.0, 3.0],
        "noise": [0.0, 0.1]
    }
}

# Test-Time Augmentation Configuration
TTA_CONFIG = {
    "num_augmentations": 5,
    "confidence_threshold": 0.5,
    "aggregation_method": "confidence_weighted"
}

# Evaluation Configuration
EVALUATION_CONFIG = {
    "batch_size": 32,
    "cross_validation_folds": 5,
    "metrics": ["accuracy", "auc", "precision", "recall", "f1_score"]
}

# Streamlit App Configuration
APP_CONFIG = {
    "title": "DeepFake Detection System",
    "max_file_size_mb": 200,
    "max_frames_for_display": 5,
    "default_use_tta": False
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_handler": True,
    "console_handler": True
}

# Paths Configuration
PATHS_CONFIG = {
    "data_dir": "data",
    "models_dir": "models", 
    "rl_agent_dir": "rl_agent",
    "results_dir": "results",
    "logs_dir": "logs"
}