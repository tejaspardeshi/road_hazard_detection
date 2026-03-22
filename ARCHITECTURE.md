# System Architecture & Design

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       INPUT LAYER                               │
├─────────────────────────────────────────────────────────────────┤
│  • Webcam/USB Camera Input  (640x480 @ 30 FPS)                 │
│  • Video File Input         (optional batch processing)          │
│  • Saved Detection Data     (for re-analysis)                   │
└─────────────────┬───────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                   DETECTION ENGINE                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐        ┌──────────────────────────┐       │
│  │  YOLOv8 Nano/   │        │  Image Preprocessing   │       │
│  │  Small/Medium    │        │  • Resize              │       │
│  │                  │        │  • Normalize           │       │
│  │  Pre-trained     │        │  • Augmentation        │       │
│  │  on COCO Dataset │─────▶│  (Optional)            │       │
│  │                  │        │                        │       │
│  │  GPU/CPU         │        └──────────────────────────┘       │
│  │  Inference       │                                           │
│  └─────────┬────────┘        ┌──────────────────────────┐       │
│            │                 │  Post-Processing       │       │
│            │                 │  • NMS (IoU=0.45)      │       │
│            │                 │  • Confidence Filter   │       │
│            └────────────────▶│  • Class Mapping       │       │
│                              └──────────────────────────┘       │
│                                            │                   │
│  Output:                                   ▼                   │
│  [List of Detections]                                           │
│  • Class, Confidence, Bounding Box, Area, etc.                │
└─────────────────┬───────────────────────────────────────────────┘
                  │
        ┌─────────┴──────────┬─────────────────┐
        ▼                    ▼                  ▼
    ┌────────────┐   ┌──────────────┐   ┌────────────┐
    │ ALERT      │   │ DATA         │   │ DISPLAY    │
    │ SYSTEM     │   │ LOGGING      │   │ MODULE     │
    └────────────┘   └──────────────┘   └────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
    ┌────────────┐   ┌──────────────┐   ┌────────────┐
    │ Audio      │   │ JSON Logs    │   │ Annotated  │
    │ + Visual   │   │ CSV Logs     │   │ Frame      │
    │ Alerts     │   │ Frame Images │   │ Display    │
    └────────────┘   └──────────────┘   └────────────┘
```

---

## Module Dependencies

```
main.py (Entry Point)
  ├── config.py (Configuration)
  │
  ├── RoadHazardDetector
  │   └── yolov8 (Ultralytics)
  │       └── torch (PyTorch)
  │           └── CUDA/cuDNN (Optional GPU)
  │
  ├── AlertSystem
  │   └── winsound (Windows) / alsa (Linux)
  │
  ├── CameraHandler
  │   └── opencv-python (cv2)
  │
  └── DataLogger
      └── json, csv, pathlib
```

---

## Data Flow Diagram

```
┌──────────────┐
│  Camera      │ 640x480 RGB Frame
└──────┬───────┘
       │
       ▼
┌──────────────────────────┐
│  CameraHandler.read()    │
│  • Capture from USB      │
│  • Resize to target      │
│  • Return numpy array    │
└──────┬───────────────────┘
       │ cv2.ndarray
       ▼
┌──────────────────────────┐
│  RoadHazardDetector      │
│  .detect(frame)          │
│  • Model inference       │
│  • Post-processing       │
│  • Filter by confidence  │
└──────┬───────────────────┘
       │ List[Detection]
       ▼
    ┌─────┴──────────┬────────────┐
    │                │            │
    ▼                ▼            ▼
┌─────────┐   ┌──────────┐  ┌─────────┐
│AlertSys │  │DataLogger│  │Display
│processes│  │logs to   │  │annotates
│detects  │  │JSON/CSV  │  │frame &
│Creates  │  │Creates   │  │shows FPS
│alerts   │  │training  │  │Renders
└─────────┘  │data      │  └─────────┘
             └──────────┘
```

---

## Class Diagram

```
┌─────────────────────────────────┐
│  RoadHazardDetectionSystem      │
├─────────────────────────────────┤
│ - detector                      │
│ - alert_system                  │
│ - camera                        │
│ - logger_obj                    │
├─────────────────────────────────┤
│ + run()                         │
│ + display_info_panel()          │
│ + print_system_info()           │
└─────────────────────────────────┘
          │
          ├─► RoadHazardDetector
          │   ├─ model: YOLO
          │   ├─ detections_history: List
          │   ├─ detect(frame) → Detections
          │   └─ warm_up()
          │
          ├─► AlertSystem
          │   ├─ enable_audio: bool
          │   ├─ enable_visual: bool
          │   ├─ process_detections() → frame
          │   └─ create_alert_summary() → stats
          │
          ├─► CameraHandler
          │   ├─ cap: VideoCapture
          │   ├─ frame_count: int
          │   ├─ read_frame() → (bool, ndarray)
          │   └─ get_frame_properties() → dict
          │
          └─► DataLogger
              ├─ json_log_file: Path
              ├─ csv_log_file: Path
              ├─ image_dir: Path
              ├─ log_frame_detections()
              └─ get_statistics() → dict
```

---

## Detection Pipeline

```
Raw Frame (640x480)
      │
      ▼
   YOLOv8 Inference
      │
      ├─► Generate predictions
      │   └─ Bounding boxes + confidence scores
      │
      ▼
   Non-Maximum Suppression (NMS)
      │
      ├─► Remove overlapping boxes (IoU > 0.45)
      │
      ▼
   Confidence Filtering
      │
      ├─► Keep only boxes with conf > 0.5
      │
      ▼
   Detection Dictionary Creation
      │
      ├─► {class, confidence, bbox, center, area, timestamp}
      │
      ▼
   List of Detections
      │
      ├─► Ready for alerts & logging
```

---

## Performance Characteristics

### Memory Usage

```
YOLOv8n:
  Model: ~200 MB (RAM)
  Runtime: ~500 MB (RAM)
  GPU: ~200 MB (VRAM)
  Total: ~2 GB system

YOLOv8s:
  Model: ~400 MB (RAM)
  Runtime: ~800 MB (RAM)
  GPU: ~400 MB (VRAM)
  Total: ~3 GB system

YOLOv8m:
  Model: ~800 MB (RAM)
  Runtime: ~1.5 GB (RAM)
  GPU: ~800 MB (VRAM)
  Total: ~4 GB system
```

### Inference Speed

```
Resolution: 640x480

Device    | yolov8n | yolov8s | yolov8m
----------|---------|---------|----------
CPU       | 60 ms   | 120 ms  | 300+ ms
(i7-10700)| 15 FPS  | 8 FPS   | 3 FPS

GPU       | 30 ms   | 35 ms   | 65 ms
(RTX 3060)| 33 FPS  | 28 FPS  | 15 FPS
```

---

## Configuration Hierarchy

```
1. Default Values (in config.py)
   │
   ├─(Highest Priority)─>─ Command Line Args
   │                      python main.py --model yolov8s.pt
   │
   ├─(Medium Priority)──> Environment Variables
   │                      set YOLO_MODEL=yolov8m.pt
   │
   └─(Lowest Priority)──> config.py Values
                         MODEL_CONFIG['model_path'] = 'yolov8n.pt'
```

---

## Alert Priority System

```
Priority Level | Examples              | Color | Audio
               |                       |       |
HIGH          | Pothole, Person, Animal| RED   | 1000Hz (200ms)
MEDIUM        | Motorcycle, Bicycle   |ORANGE | 600Hz (150ms)
LOW           | Vehicle               | BLUE  | 400Hz (100ms)
```

---

## Data Flow Diagram - Training

```
Collected Detection Data
  ├─ JSON logs (detections.json)
  ├─ CSV logs (detections.csv)
  └─ Frame images (images/)
        │
        ▼
User Annotations (if needed)
  ├─ Verify/correct bbox
  ├─ Fix class labels
  └─ Remove false positives
        │
        ▼
Create Data.yaml
  ├─ Define train/val/test splits
  ├─ List class names
  └─ Point to image directories
        │
        ▼
Fine-tuning Training
  ├─ Load base model (YOLOv8)
  ├─ Load custom dataset
  ├─ Train with labeled data
  │   └─ Loss: Detection + Classification
  └─ Validate on val set
        │
        ▼
Model Export
  ├─ Best weights saved
  ├─ Optional: ONNX format
  └─ Optional: TensorRT (GPU optimization)
        │
        ▼
Deploy
  └─ Replace model_path in config.py
```

---

## Error Handling Flow

```
Runtime Error
    │
    ├─→ Logging (logger.error())
    │
    ├─→ Graceful Degradation
    │   ├─ Skip problematic frame
    │   ├─ Log error details
    │   └─ Continue processing
    │
    └─→ User Notification
        └─ Display error message
```

---

## Optimization Techniques Used

### 1. Model Optimization

- YOLOv8 Nano for CPU inference
- Dynamic input sizing
- Batch processing support

### 2. Processing Optimization

- Non-Maximum Suppression
- Confidence thresholding
- Frame skipping (configurable)

### 3. Memory Optimization

- Generator-based frame reading
- Circular buffer for frame history
- Lazy loading of images

### 4. GPU Optimization

- Automatic GPU detection
- CUDA support via PyTorch
- Optional TensorRT compilation

---

## Security Considerations

```
1. Camera Access
   ├─ Request user permission
   └─ Log camera usage

2. Data Privacy
   ├─ Store logs locally
   ├─ Encrypt sensitive data (optional)
   └─ User control over data retention

3. Model Security
   ├─ Use official ultralytics models
   ├─ Verify model checksums
   └─ Don't run untrusted models

4. Audio/Disk
   ├─ Disk space management
   └─ Audio buffer limits
```

---

## Scalability Architecture

```
Current (Single Camera)
└─ One detector instance
   └─ Single USB camera
   └─ One alert system

Future (Multi-Camera)
├─ Multiple detector instances
│  └─ Thread pool for parallel detection
├─ Camera selection UI
└─ Synchronized alerts

Future (Cloud Integration)
├─ Network streaming
├─ Remote model serving
└─ Cloud-based analytics
```

---

## API Contract

### Detection Interface

```python
detector.detect(frame: np.ndarray)
    → (annotated_frame, detections, stats)

Where detection = {
    'class': str,
    'confidence': float,
    'bbox': (x1, y1, x2, y2),
    'center': (x, y),
    'area': int,
    'timestamp': datetime
}
```

### Alert Interface

```python
alert_system.process_detections(frame, detections)
    → alert_frame with visual annotations

alert_system.create_alert_summary(detections)
    → {'total_hazards': int, 'high_priority': int, ...}
```

---

## Testing Strategy

```
Unit Tests:
├─ detector.detect() on known images
├─ alert_system.process_detections()
└─ data_logger.log_frame_detections()

Integration Tests:
├─ Full pipeline with video file
├─ GPU/CPU switching
└─ Alert system triggering

Performance Tests:
├─ FPS benchmarking
├─ Memory profiling
└─ Latency measurement
```

---

**Architecture Version:** 1.0  
**Last Updated:** 2024
