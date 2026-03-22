"""
Advanced Configuration Examples
Customize the system for your specific use case
"""

# ==============================================================================

# EXAMPLE 1: Highway Monitoring System (High Speed)

# ==============================================================================

EXAMPLE_1_CONFIG = {
'MODEL_CONFIG': {
'model_path': 'models/yolov8m.pt', # Medium model - good balance
'confidence_threshold': 0.6, # Higher threshold = fewer false positives
'iou_threshold': 0.45,
},

    'CAMERA_CONFIG': {
        'camera_index': 0,
        'frame_width': 480,     # Lower resolution = faster
        'frame_height': 360,
        'fps': 30,
    },

    'ALERT_CONFIG': {
        'enable_visual_alert': True,
        'enable_audio_alert': True,
        'alert_duration': 1,    # Quick alerts
        'audio_volume': 0.9,    # Louder
    },

    'PERFORMANCE_CONFIG': {
        'max_fps': 30,
        'frame_skip': 1,
        'use_gpu': True,
    }

}

# ==============================================================================

# EXAMPLE 2: Urban Delivery Vehicle (Balanced)

# ==============================================================================

EXAMPLE_2_CONFIG = {
'MODEL_CONFIG': {
'model_path': 'models/yolov8s.pt', # Balanced
'confidence_threshold': 0.5,
'iou_threshold': 0.45,
},

    'CAMERA_CONFIG': {
        'camera_index': 0,
        'frame_width': 640,
        'frame_height': 480,
        'fps': 30,
    },

    'ALERT_CONFIG': {
        'enable_visual_alert': True,
        'enable_audio_alert': True,
        'alert_duration': 2,
        'audio_volume': 0.7,
    },

    'PERFORMANCE_CONFIG': {
        'max_fps': 25,
        'frame_skip': 1,
        'use_gpu': True,
    }

}

# ==============================================================================

# EXAMPLE 3: Research/Data Collection (High Accuracy)

# ==============================================================================

EXAMPLE_3_CONFIG = {
'MODEL_CONFIG': {
'model_path': 'models/yolov8m.pt', # More accurate
'confidence_threshold': 0.4, # Lower = more detections
'iou_threshold': 0.45,
},

    'CAMERA_CONFIG': {
        'camera_index': 0,
        'frame_width': 1280,    # Higher resolution
        'frame_height': 720,
        'fps': 30,
    },

    'ALERT_CONFIG': {
        'enable_visual_alert': True,
        'enable_audio_alert': False,  # Disable for continuous recording
        'alert_duration': 3,
    },

    'LOGGING_CONFIG': {
        'enable_logging': True,
        'log_detections': True,
        'save_frames': True,
        'save_interval': 1,  # Save every frame
    },

    'PERFORMANCE_CONFIG': {
        'max_fps': 20,
        'frame_skip': 1,
        'use_gpu': True,
    }

}

# ==============================================================================

# EXAMPLE 4: Low-Power Device (Budget Laptop)

# ==============================================================================

EXAMPLE_4_CONFIG = {
'MODEL_CONFIG': {
'model_path': 'models/yolov8n.pt',
'confidence_threshold': 0.7, # Very high threshold
'iou_threshold': 0.45,
},

    'CAMERA_CONFIG': {
        'camera_index': 0,
        'frame_width': 320,     # Very low resolution
        'frame_height': 240,
        'fps': 15,
    },

    'ALERT_CONFIG': {
        'enable_visual_alert': True,
        'enable_audio_alert': True,
        'alert_duration': 1,
    },

    'LOGGING_CONFIG': {
        'enable_logging': False,  # Disable to save resources
    },

    'PERFORMANCE_CONFIG': {
        'max_fps': 15,
        'frame_skip': 2,        # Skip frames
        'use_gpu': False,       # CPU only
    }

}

# ==============================================================================

# EXAMPLE 5: Nighttime/Low-Light Conditions

# ==============================================================================

EXAMPLE_5_CONFIG = {
'MODEL_CONFIG': {
'model_path': 'models/yolov8s.pt',
'confidence_threshold': 0.4, # Lower threshold for low light
'iou_threshold': 0.45,
},

    'CAMERA_CONFIG': {
        'camera_index': 0,
        'frame_width': 640,
        'frame_height': 480,
        'fps': 30,
    },

    'ALERT_CONFIG': {
        'enable_visual_alert': True,
        'enable_audio_alert': True,
        'audio_volume': 1.0,    # Maximum volume
    },

    # Note: May need to adjust camera settings
    # - Increase ISO
    # - Increase exposure
    # - Reduce frame rate to gather more light

}

# ==============================================================================

# EXAMPLE 6: Custom Multi-Class Detection Focus

# ==============================================================================

CUSTOM_CLASSES_CONFIG = {
'ALERT_CONFIG': {
'alert_classes': {
'pothole': {'color': (0, 0, 255), 'priority': 'CRITICAL'},
'pedestrian': {'color': (0, 255, 0), 'priority': 'HIGH'},
'motorcycle': {'color': (0, 165, 255), 'priority': 'HIGH'},
'car': {'color': (255, 0, 0), 'priority': 'MEDIUM'},
'bicycle': {'color': (0, 255, 255), 'priority': 'MEDIUM'},
'truck': {'color': (255, 0, 255), 'priority': 'MEDIUM'},
}
}
}

# ==============================================================================

# USAGE INSTRUCTIONS

# ==============================================================================

"""
To use these configurations:

1. Copy the desired example to your main config.py
2. Adjust as needed for your specific setup
3. Run: python main.py --info (to verify settings)
4. Run: python main.py

Examples:

For Highway Speeds:
Copy EXAMPLE_1_CONFIG to config.py
Run: python main.py

For Research:
Copy EXAMPLE_3_CONFIG to config.py
Run: python main.py

For Budget Hardware:
Copy EXAMPLE_4_CONFIG to config.py
Run: python main.py
"""

# ==============================================================================

# PERFORMANCE TUNING GUIDE

# ==============================================================================

"""
Parameter Effects on Performance:

1. Model Size (Most Impact)
   yolov8n (nano): 15 FPS (CPU), 35 FPS (GPU) - Fastest
   yolov8m (medium): 8 FPS (CPU), 60 FPS (GPU) - Recommended
   yolov8s (small): 8 FPS (CPU), 28 FPS (GPU)
   yolov8m (medium): 3 FPS (CPU), 15 FPS (GPU) - For batch processing
   yolov8l (large): 1 FPS (CPU), 8 FPS (GPU) - Only on high-end GPU

2. Image Resolution
   320x240: +80% FPS
   480x360: +40% FPS
   640x480: baseline (recommended minimum)
   1280x720: -50% FPS

3. Confidence Threshold
   0.9: +30% FPS (fewer detections)
   0.5: baseline
   0.3: -20% FPS (more detections)

4. Frame Skip
   Skip=1: Process all frames
   Skip=2: Process every other frame (+100% FPS)
   Skip=5: Process every 5th frame (+400% FPS)

5. GPU Usage
   With GPU: 2-3x FPS improvement
   Requires CUDA setup

Recommended Configurations:

For 30+ FPS on CPU:

- yolov8m model
- 320x240 resolution
- confidence threshold 0.6
- frame skip 1

For 30+ FPS on budget GPU (GTX 1660):

- yolov8s model
- 640x480 resolution
- confidence threshold 0.5
- frame skip 1

For 60+ FPS on high-end GPU (RTX 3080+):

- yolov8m model
- 1280x720 resolution
- confidence threshold 0.4
- frame skip 1
  """
