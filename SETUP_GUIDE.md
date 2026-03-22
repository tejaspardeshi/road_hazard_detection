# Complete Step-by-Step Setup Guide

## Introduction

This guide will walk you through setting up the Road Hazard Detection System from start to finish. Follow each step carefully.

**Estimated Time: 30-45 minutes**

---

## Part 1: Prerequisites Check (5 minutes)

### Step 1.1: Check Python Installation

**Windows (Command Prompt):**

```bash
python --version
```

**Linux/Mac (Terminal):**

```bash
python3 --version
```

Expected output: `Python 3.8` or higher

❌ **If Python not found:**

- Download from: https://www.python.org/downloads/
- **Important (Windows):** Check "Add Python to PATH" during installation
- Restart Command Prompt/Terminal after installation

### Step 1.2: Verify Git (Optional but Recommended)

```bash
git --version
```

If not found, download from: https://git-scm.com/

---

## Part 2: Project Setup (5 minutes)

### Step 2.1: Navigate to Project

**Windows (Command Prompt):**

```bash
cd d:\New\ p\road_hazard_detection
```

**Linux/Mac (Terminal):**

```bash
cd ~/path/to/road_hazard_detection
```

### Step 2.2: Create Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Success indicator:** Your terminal should show `(venv)` prefix

---

## Part 3: Install Dependencies (10-15 minutes)

### Step 3.1: Upgrade pip

```bash
python -m pip install --upgrade pip
```

### Step 3.2: Install Required Packages

```bash
pip install -r requirements.txt
```

**What's being installed:**

- numpy: Numerical computing
- opencv-python: Computer vision
- torch: Deep learning framework
- ultralytics: YOLO implementation
- pandas: Data analysis
- PyYAML: Configuration files

**Installation time: 5-15 minutes** (depends on internet)

### Step 3.3: Verify Installation

```bash
python check_installation.py
```

Expected output:

```
✅ Python 3.10.0 - OK
✅ numpy - OK
✅ cv2 - OK
✅ torch - OK
✅ ultralytics - OK
...
```

---

## Part 4: Download Models (5-10 minutes)

### Step 4.1: Download YOLOv8 Model

```bash
python download_models.py --model yolov8m
```

**Models available:**

- `yolov8n` (nano): 50MB - Fastest on CPU
- `yolov8s` (small): 100MB - Better accuracy
- `yolov8m` (medium): 200MB - Recommended for good balance (current)

**Download time: 1-5 minutes** (depends on internet)

### Step 4.2: Verify Model Download

```bash
# Check if model file exists
dir models\  # Windows
ls models/   # Linux/Mac
```

Should show: `yolov8m.pt` (~200MB)

---

## Part 5: Camera Setup (5 minutes)

### Step 5.1: Connect Camera

- Plug in USB webcam OR
- Use built-in laptop camera
- No additional drivers needed (Windows 10/11 includes generic drivers)

### Step 5.2: Test Camera

```bash
python check_installation.py
```

Look for camera information in output:

```
✅ Camera: Available (1280x720 @ 30 FPS)
```

---

## Part 6: Run System (5 minutes)

### Step 6.1: Start Detection

**Quick Start:**

```bash
python main.py
```

**With Custom Model:**

```bash
python main.py --model models/yolov8s.pt
```

**Show System Info Only:**

```bash
python main.py --info
```

### Step 6.2: Use System

You should see:

1. Camera feed displayed
2. Bounding boxes around objects
3. Real-time FPS counter
4. Detection statistics

**Controls:**

- `q` = Quit
- `s` = Save screenshot

### Step 6.3: Check Output

- **Logs:** `data/logs/detections.json`
- **CSV Data:** `data/logs/detections.csv`
- **Screenshots:** `data/logs/` folder

---

## Part 7: GPU Setup (Optional - 10 minutes)

Only if you have NVIDIA GPU

### Step 7.1: Check GPU

```bash
python check_installation.py
```

Look for GPU information:

```
✅ GPU: NVIDIA GeForce RTX 3060 - AVAILABLE
```

If not found, continue with Part 8

### Step 7.2: Install CUDA

Follow [CUDA_SETUP.md](CUDA_SETUP.md) for detailed instructions

**After CUDA Installation:**

```bash
python check_installation.py
```

Should now show GPU with CUDA version

---

## Part 8: Configuration (Optional - 5 minutes)

### Step 8.1: Edit Configuration

Open `config.py` in text editor

Common customizations:

```python
# Faster performance
MODEL_CONFIG['model_path'] = 'models/yolov8m.pt'
CAMERA_CONFIG['frame_width'] = 480
CAMERA_CONFIG['frame_height'] = 360

# Better accuracy
MODEL_CONFIG['confidence_threshold'] = 0.4
CAMERA_CONFIG['frame_width'] = 1280
CAMERA_CONFIG['frame_height'] = 720

# Disable alerts
ALERT_CONFIG['enable_audio_alert'] = False
```

### Step 8.2: Choose Preset Configuration

See [ADVANCED_CONFIG.md](ADVANCED_CONFIG.md) for common scenarios

---

## Part 9: Train Custom Model (Optional - 30+ minutes)

Only if you want to train on your own data

### Step 9.1: Prepare Dataset

```bash
python train_model.py --setup-only
```

Creates folder structure:

```
data/training_data/
├── images/{train,val,test}/
└── labels/{train,val,test}/
```

### Step 9.2: Annotate Images

Use LabelImg or Roboflow to create YOLO format annotations

### Step 9.3: Create data.yaml

Create `data.yaml`:

```yaml
path: data/training_data
train: images/train
val: images/val
test: images/test

nc: 8
names:
  0: pothole
  1: person
  ...
```

### Step 9.4: Train

```bash
python train_model.py --data data.yaml --epochs 50
```

---

## Part 10: Troubleshooting

### Issue: ModuleNotFoundError

**Solution:**

```bash
pip install -r requirements.txt
```

### Issue: Camera Not Found

**Solutions:**

1. Check USB connection
2. Test different camera index:
   ```bash
   # Edit config.py
   CAMERA_CONFIG['camera_index'] = 1  # Try different camera
   ```
3. Check Windows camera permissions
4. Use different USB port

### Issue: Low FPS (< 15)

**Solutions (in order):**

1. Reduce resolution in config.py:

   ```python
   CAMERA_CONFIG['frame_width'] = 480
   CAMERA_CONFIG['frame_height'] = 360
   ```

2. Use faster model:

   ```bash
   python main.py --model models/yolov8n.pt
   ```

3. Disable logging:

   ```bash
   python main.py --no-logging
   ```

4. Install CUDA/GPU support (see Part 7)

### Issue: GPU Not Detected

**Solution:** Follow [CUDA_SETUP.md](CUDA_SETUP.md)

### Issue: Audio Not Working

**Windows:**

- Check volume is not muted
- Run as Administrator (for speaker access)

**Linux:**

```bash
sudo apt install alsa-utils
```

**Mac:**

- Should work out of box

---

## Part 11: Next Steps

### Option A: Just Use It

You're done! Run `python main.py` anytime

### Option B: Continuous Learning

1. Collect detection data (automatic logging enabled)
2. Periodic fine-tuning with new data
3. Better model over time

### Option C: Integration

- Custom vehicle system integration
- Cloud logging setup
- Mobile app alerts
- Real-time dashboard

---

## Part 12: Performance Tune

### For Maximum Speed (30+ FPS on CPU)

```python
# config.py
MODEL_CONFIG['model_path'] = 'models/yolov8n.pt'
CAMERA_CONFIG['frame_width'] = 480
MODEL_CONFIG['confidence_threshold'] = 0.6
```

### For Maximum Accuracy

```python
# config.py
MODEL_CONFIG['model_path'] = 'models/yolov8m.pt'
CAMERA_CONFIG['frame_width'] = 1280
MODEL_CONFIG['confidence_threshold'] = 0.3
```

---

## Helpful Commands Reference

```bash
# Check system
python main.py --info

# Generate analytics report
python analyze_data.py

# Process video file
python batch_process.py myvideo.mp4 --output output.mp4

# List models
python download_models.py --list

# Check installation
python check_installation.py

# Train from scratch
python train_model.py --setup-only

# Activate virtual environment (Windows)
venv\Scripts\activate

# Activate virtual environment (Linux/Mac)
source venv/bin/activate
```

---

## File Structure Summary

```
road_hazard_detection/
├── main.py                    # ⭐ Main application
├── config.py                  # ⭐ Configuration
├── check_installation.py       # Verify setup
├── download_models.py         # Download YOLO
├── train_model.py            # Train custom model
├── analyze_data.py           # Analyze logs
├── batch_process.py          # Batch processing
│
├── src/                       # Source code
│   ├── detection/detector.py
│   ├── alerts/alert_system.py
│   ├── training/fine_tune.py
│   └── utils/{camera,logger}
│
├── models/                    # YOLO models
│   └── yolov8m.pt
│
└── data/                      # Output data
    ├── logs/{detections,images}
    └── training_data/{images,labels}
```

---

## Success Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Model downloaded (`python download_models.py --model yolov8m`)
- [ ] Camera working (`python check_installation.py`)
- [ ] Application runs (`python main.py`)
- [ ] Detections visible in video window
- [ ] Logs created in `data/logs/`

---

## Getting Help

1. **Installation Issues:** Check Part 10 Troubleshooting
2. **Low Performance:** See Part 12 Performance Tune
3. **Video Format Issues:** Review batch_process.py
4. **Google Search:** "[Issue] YOLOv8 installation"
5. **GitHub Issues:** https://github.com/ultralytics/yolov8/issues

---

**You're now ready to detect hazards in real-time! 🚀**
