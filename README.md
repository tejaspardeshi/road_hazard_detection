# Road Hazard Detection System

## Real-time Pothole & Object Detection for Vehicles

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.5+-green.svg)
![YOLOv8](https://img.shields.io/badge/YOLO-v8-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

### 🎯 Overview

A comprehensive, production-ready real-time detection system that identifies:

- **Potholes** on road surfaces
- **Vehicles** (cars, trucks, buses, motorcycles)
- **Pedestrians & Animals** on roads
- **Other road hazards**

The system provides **real-time audio and visual alerts** to help drivers avoid accidents. It runs efficiently on laptop hardware (CPU/GPU) with a standard webcam.

**Key Features:**

- ✅ Real-time detection with **30+ FPS**
- ✅ Works on **CPU and GPU** (automatic detection)
- ✅ Audio alerts via system speaker
- ✅ Visual alerts with bounding boxes
- ✅ Data logging for model fine-tuning
- ✅ Continuous learning capabilities
- ✅ Easy integration with vehicle systems

---

## 📋 System Requirements

### Hardware Requirements

- **Processor**: Intel i5/i7 or equivalent (8+ cores recommended)
- **RAM**: 8GB minimum (16GB recommended)
- **GPU**: NVIDIA GPU with CUDA support (optional, for better performance)
  - Supported: GeForce RTX 2060+ / GTX 1660+
  - Compute Capability: 5.0+
- **Webcam**: 1080p USB camera or vehicle dash cam
- **Storage**: 2GB for model and data

### Software Requirements

- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8 or higher
- **CUDA** (optional): 11.8+ for GPU acceleration
- **cuDNN** (optional): For GPU support

### Internet

- Required for initial setup (model download)
- Not required during operation

---

## 🚀 Step-by-Step Installation Guide

### Step 1: Navigate to Project Directory

```bash
cd d:\New\ p\road_hazard_detection
```

### Step 2: Create Python Virtual Environment

**On Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**On Linux/Mac:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Upgrade pip

```bash
python -m pip install --upgrade pip
```

### Step 4: Install Required Packages

```bash
pip install -r requirements.txt
```

**Installation time: 5-15 minutes** (depends on internet speed)

**If CUDA/GPU is available, also install:**

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Step 5: Download YOLO Model

The system uses lightweight YOLOv8 Nano model:

```bash
python download_models.py --model yolov8n
```

**Alternative models:**

```bash
python download_models.py --model yolov8s  # Faster, more accurate
python download_models.py --model yolov8m  # Medium
python download_models.py --list           # See all available
```

**Download size:** ~50MB (nano), ~100MB (small)

### Step 6: Verify Installation

```bash
python main.py --info
```

You should see system information and GPU detection status.

---

## 💻 Running the Application

### Basic Usage

```bash
python main.py
```

### Advanced Options

```bash
# With specific model
python main.py --model models/yolov8s.pt

# Without data logging (faster)
python main.py --no-logging

# Headless mode (no display, for servers)
python main.py --headless

# Show system info and exit
python main.py --info
```

### Keyboard Controls While Running

| Key | Action           |
| --- | ---------------- |
| `q` | Quit application |
| `s` | Save screenshot  |
| `r` | Reset statistics |

---

## 📊 Understanding the Display

```
┌─────────────────────────────────────────────────────────────┐
│ Road Hazard Detection System - 14:30:45              [Status]│
├─────────────────────────────────────────────────────────────┤
│                                                              │
│    [Live Video Feed with Detections]                        │
│                                                              │
│    [Bounding boxes around detected objects]                 │
│    [Color-coded alerts: RED=High Priority]                  │
│    [Green boxes for detected objects]                       │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│ FPS: 28.5                                                    │
│ Detections: 3                                                │
│ High Priority: 1                                             │
│ Medium Priority: 2                                           │
└─────────────────────────────────────────────────────────────┘
```

### Color Coding

- 🔴 **Red** (HIGH): Potholes, pedestrians, animals
- 🟢 **Green**: Pedestrians
- 🔵 **Blue**: Vehicles (cars, trucks, buses)
- 🟠 **Orange**: Motorcycles, cyclists

---

## 🎓 Configuration Guide

Edit `config.py` to customize behavior:

### Model Configuration

```python
MODEL_CONFIG = {
    'model_path': 'models/yolov8n.pt',  # Path to model
    'confidence_threshold': 0.5,        # 0.0-1.0 (higher = fewer detections)
    'iou_threshold': 0.45,              # IoU for NMS
}
```

### Camera Configuration

```python
CAMERA_CONFIG = {
    'camera_index': 0,      # 0=primary, 1=secondary camera
    'frame_width': 640,     # Resolution (lower = faster)
    'frame_height': 480,
    'fps': 30,
}
```

### Alert Configuration

```python
ALERT_CONFIG = {
    'enable_visual_alert': True,
    'enable_audio_alert': True,
    'alert_duration': 2,        # Seconds
    'audio_volume': 0.7,        # 0.0-1.0
}
```

### Performance Tuning

```python
PERFORMANCE_CONFIG = {
    'max_fps': 30,
    'frame_skip': 1,    # Skip every Nth frame (1=process all)
    'use_gpu': True,    # Enable GPU if available
}
```

---

## 🧠 Model Fine-Tuning & Training

### Step 1: Prepare Your Dataset

Create dataset structure:

```bash
python train_model.py --setup-only
```

This creates:

```
data/training_data/
├── images/
│   ├── train/  (70% of images)
│   ├── val/    (20% of images)
│   └── test/   (10% of images)
└── labels/
    ├── train/  (YOLO format annotations)
    ├── val/
    └── test/
```

### Step 2: Annotate Images

**Recommended annotation tools:**

- **Roboflow**: https://roboflow.com/
- **CVAT**: https://github.com/opencv/cvat
- **LabelImg**: https://github.com/heartexlabs/labelImg

**Annotation format: YOLO (.txt files)**

```
<class_id> <x_center_norm> <y_center_norm> <width_norm> <height_norm>
0 0.5 0.5 0.3 0.4
```

### Step 3: Create data.yaml

```yaml
path: /path/to/dataset
train: images/train
val: images/val
test: images/test

nc: 8 # Number of classes
names:
  0: pothole
  1: person
  2: car
  3: truck
  4: motorcycle
  5: bicycle
  6: dog
  7: cat
```

### Step 4: Train Model

```bash
# Fine-tune with default settings
python train_model.py --data data.yaml --epochs 50

# Custom parameters
python train_model.py --data data.yaml \
    --epochs 100 \
    --batch-size 16 \
    --lr 0.001 \
    --model yolov8s.pt
```

**Training time:** 30 minutes - 2 hours (depends on GPU and dataset size)

### Step 5: Use Trained Model

```bash
python main.py --model runs/road_hazard_detection/fine_tune/weights/best.pt
```

---

## 📊 Data Logging & Analytics

### Logged Data Structure

Detection logs are saved in `data/logs/`:

```
data/logs/
├── detections.json    # Detailed detection data
├── detections.csv     # CSV format for analysis
├── detections.log     # Plain text log
└── images/            # Frames with detections (sampling)
    ├── frame_100.jpg
    ├── frame_200.jpg
    └── ...
```

### Analyzing Logged Data

```python
import json
import pandas as pd

# Read JSON logs
with open('data/logs/detections.json') as f:
    data = json.load(f)

# Read CSV logs
df = pd.read_csv('data/logs/detections.csv')

# Get statistics
print(df.groupby('class').size())
print(df['confidence'].describe())
```

### Export Data for Training

The logged data is ready for creating custom training datasets:

1. Images are saved in `data/logs/images/`
2. Detections are in `detections.json`
3. Convert to YOLO format and use for fine-tuning

---

## ⚡ Performance Optimization

### For Slow Performance (FPS < 15)

1. **Reduce resolution:**

   ```python
   CAMERA_CONFIG = {
       'frame_width': 480,   # Reduced from 640
       'frame_height': 360,
   }
   ```

2. **Use faster model:**

   ```bash
   python main.py --model models/yolov8n.pt
   ```

3. **Skip frames:**

   ```python
   PERFORMANCE_CONFIG = {
       'frame_skip': 2,  # Process every 2nd frame
   }
   ```

4. **Disable logging:**

   ```bash
   python main.py --no-logging
   ```

5. **Lower confidence threshold:**
   ```python
   MODEL_CONFIG = {
       'confidence_threshold': 0.6,  # Fewer detections = faster
   }
   ```

### For Better Accuracy

1. **Use larger model:**

   ```bash
   python main.py --model models/yolov8m.pt
   ```

2. **Lower confidence threshold:**

   ```python
   MODEL_CONFIG = {
       'confidence_threshold': 0.4,  # More detections
   }
   ```

3. **Enable GPU acceleration:**
   - Install CUDA 11.8+
   - Install cuDNN 8.6+
   - Model will auto-detect GPU

---

## 🔧 Troubleshooting

### Error: "Module not found"

```bash
pip install -r requirements.txt
```

### Error: "Camera not detected"

- Check USB connection
- Try different camera index: `python main.py --model yolov8n.pt --camera 1`
- Grant camera permissions (Windows/Linux)

### Low FPS Performance

See "Performance Optimization" section above

### GPU Not Being Used

```bash
python main.py --info  # Check device in output
```

If CPU is listed:

1. Install CUDA 11.8+: https://developer.nvidia.com/cuda-toolkit
2. Install cuDNN: https://developer.nvidia.com/cudnn
3. Reinstall PyTorch: `pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118`

### Audio Alerts Not Working

- Windows: Make sure volume is not muted
- Linux: Install audio packages: `sudo apt install alsa-utils`
- macOS: Built-in support

---

## 📈 Real-World Usage Scenarios

### Scenario 1: Vehicle Mounted System

```bash
# High accuracy, allow some latency
python main.py --model models/yolov8m.pt
```

### Scenario 2: Highway Patrol

```bash
# High speed, need quick alerts
python main.py --model models/yolov8n.pt --no-logging
```

### Scenario 3: Urban Delivery Vehicle

```bash
# Balance speed and accuracy
python main.py --model models/yolov8s.pt
```

### Scenario 4: Research/Training Data Collection

```bash
# Log everything for dataset building
python main.py --model models/yolov8n.pt
```

---

## 📁 Project Structure

```
road_hazard_detection/
├── main.py                      # Main application
├── config.py                    # Configuration file
├── train_model.py              # Training script
├── download_models.py          # Model downloader
├── requirements.txt            # Python dependencies
│
├── src/
│   ├── detection/
│   │   └── detector.py         # YOLO detector
│   ├── alerts/
│   │   └── alert_system.py     # Alert handling
│   ├── training/
│   │   └── fine_tune.py        # Model training
│   └── utils/
│       ├── camera_handler.py   # Camera input
│       └── data_logger.py      # Data logging
│
├── models/
│   └── yolov8n.pt            # Downloaded models
│
└── data/
    ├── logs/                  # Detection logs
    │   ├── detections.json
    │   ├── detections.csv
    │   └── images/
    └── training_data/         # For custom training
        ├── images/
        └── labels/
```

---

## 🔍 API Reference

### RoadHazardDetector

```python
from src.detection.detector import RoadHazardDetector

detector = RoadHazardDetector('models/yolov8n.pt')

# Detect objects
annotated_frame, detections, stats = detector.detect(frame)

# Info
info = detector.get_model_info()
print(f"Device: {info['device']}")
```

### AlertSystem

```python
from src.alerts.alert_system import AlertSystem

alerts = AlertSystem(enable_audio=True)

# Process detections
alert_frame = alerts.process_detections(frame, detections)

# Get summary
summary = alerts.create_alert_summary(detections)
```

### DataLogger

```python
from src.utils.data_logger import DataLogger

logger = DataLogger('data/logs')

# Log detections
logger.log_frame_detections(frame, detections, save_frame=True)

# Statistics
stats = logger.get_statistics()
```

---

## 📚 Additional Resources

### Official Documentation

- YOLO: https://docs.ultralytics.com/
- OpenCV: https://docs.opencv.org/
- PyTorch: https://pytorch.org/docs/

### Dataset Resources

- BDD100K: https://bdd-data.berkeley.edu/
- KITTI Dataset: http://www.cvlibs.net/datasets/kitti/
- Roboflow Universe: https://universe.roboflow.com/

### Community

- YOLOv8 Community: https://github.com/ultralytics/yolov8
- OpenCV Forum: https://answers.opencv.org/

---

## ⚖️ License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Contributions welcome! Areas:

- [ ] Improved pothole detection algorithm
- [ ] Additional object classes
- [ ] Mobile app integration
- [ ] Cloud logging support
- [ ] Real-time map integration

---

## ⚠️ Disclaimer

This system is a **detection aid** and should not be the sole basis for driving decisions. Always maintain safe driving practices. The system's accuracy depends on various factors including lighting conditions, camera quality, and road conditions.

---

## 📞 Support

For issues and questions:

1. Check Troubleshooting section
2. Review config.py settings
3. Check GPU/CUDA installation
4. Verify camera connection
5. Review application logs in `data/logs/`

---

**Happy detecting! Safe roads ahead! 🛣️✅**
