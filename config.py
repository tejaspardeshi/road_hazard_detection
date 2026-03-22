"""
Configuration file for Road Hazard Detection System
"""

# Model Configuration
MODEL_CONFIG = {
    'model_path': 'models/yolov8m.pt',  # YOLOv8 medium
    'model_type': 'yolov8m',  # nano, small, medium, large, xlarge
    'confidence_threshold': 0.5,  # Confidence threshold for detections
    'iou_threshold': 0.45,  # IoU threshold for NMS
}

# Camera Configuration
CAMERA_CONFIG = {
    'camera_index': 0,  # Default camera (0 = primary camera)
    'frame_width': 640,
    'frame_height': 480,
    'fps': 30,
}

# Alert Configuration
ALERT_CONFIG = {
    'enable_visual_alert': True,
    'enable_audio_alert': True,
    'alert_duration': 2,  # seconds
    'audio_volume': 0.7,
    'alert_classes': {
        'pothole': {'color': (0, 0, 255), 'priority': 'high'},  # Red
        'vehicle': {'color': (255, 0, 0), 'priority': 'medium'},  # Blue
        'person': {'color': (0, 255, 0), 'priority': 'high'},  # Green
        'animal': {'color': (0, 165, 255), 'priority': 'high'},  # Orange
        'cyclist': {'color': (255, 255, 0), 'priority': 'high'},  # Cyan
    }
}

# Display Configuration
DISPLAY_CONFIG = {
    'show_fps': True,
    'show_confidence': True,
    'border_thickness': 2,
    'font_scale': 0.6,
    'font_thickness': 2,
}

# Training Configuration
TRAINING_CONFIG = {
    'epochs': 50,
    'batch_size': 16,
    'learning_rate': 0.001,
    'device': 'cuda' if True else 'cpu',  # Will auto-detect GPU
    'data_augmentation': True,
}

# Logging Configuration
LOGGING_CONFIG = {
    'enable_logging': True,
    'log_detections': True,
    'log_directory': 'data/logs',
    'save_frames': True,
    'save_interval': 10,  # Save frame every N detections
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    'max_fps': 30,
    'frame_skip': 1,  # Process every Nth frame
    'use_gpu': True,
}

# Classes list for detection
CLASSES = [
    'pothole',
    'vehicle',
    'person',
    'animal',
    'motorcycle',
    'cyclist',
    'truck',
    'bus',
    'dog',
    'cat',
    'bird',
]

# Alert Sounds (can be customized)
ALERT_SOUNDS = {
    'pothole': 'notification',  # High priority beep
    'vehicle': 'warning',  # Medium priority
    'person': 'alarm',  # High priority
    'animal': 'alarm',  # High priority
}
