# CUDA/GPU Setup Guide

## Why GPU?

- **FPS Improvement**: 15-20 FPS (CPU) → 30+ FPS (GPU)
- **Better Accuracy**: Can run larger models in real-time
- **Lower Latency**: Faster detections for critical alerts

## System Requirements

- **GPU**: NVIDIA GeForce RTX 2060+ / GTX 1660+ or better
- **Memory**: 2GB+ VRAM on GPU
- **Compute Capability**: 5.0 or higher

### Check GPU

**Windows Command Prompt:**

```bash
nvidia-smi
```

If no output, NVIDIA GPU not detected.

## Installation Steps

### Step 1: Install NVIDIA CUDA Toolkit

**For Windows:**

1. Download CUDA 11.8: https://developer.nvidia.com/cuda-11-8-0-download-archive
2. Run installer
3. Select: Custom → CUDA, cuDNN

**For Linux (Ubuntu):**

```bash
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-keyring_1.0-1_all.deb
sudo dpkg -i cuda-keyring_1.0-1_all.deb
sudo apt-get update
sudo apt-get install cuda-11-8
```

### Step 2: Install cuDNN

1. Download from: https://developer.nvidia.com/cudnn
2. Extract to CUDA installation directory
   - Windows: `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8`
   - Linux: `/usr/local/cuda`

### Step 3: Add to PATH

**Windows:**

1. System Properties → Environment Variables
2. Add to PATH:
   - `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\bin`
   - `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\libnvvp`

**Linux:**

```bash
echo 'export PATH=/usr/local/cuda/bin:$PATH' >> ~/.bashrc
source ~/.bashrc
```

### Step 4: Update PyTorch

```bash
# With GPU support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Verify GPU is detected
python -c "import torch; print(f'GPU available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name()}')"
```

### Step 5: Verify YOLO GPU Usage

```bash
python main.py --info
# Should show: Device: cuda
```

## Performance Metrics

### FPS Comparison

| Model   | CPU (i7) | GPU (RTX 3060) |
| ------- | -------- | -------------- |
| YOLOv8n | 15 FPS   | 35 FPS         |
| YOLOv8s | 8 FPS    | 28 FPS         |
| YOLOv8m | 3 FPS    | 15 FPS         |

### Memory Usage

| Model   | VRAM  | RAM   |
| ------- | ----- | ----- |
| YOLOv8n | 200MB | 1.5GB |
| YOLOv8s | 400MB | 2GB   |
| YOLOv8m | 800MB | 3GB   |

## Troubleshooting

### cuda not found

```bash
pip install --upgrade cuda-python
```

### GPU not detected

```bash
# Check CUDA
nvidia-smi

# Reinstall PyTorch
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### OutOfMemory Error

1. Reduce batch size in config.py
2. Use smaller model (yolov8n instead of yolov8m)
3. Reduce frame resolution

## Optional: TensorRT Optimization

For maximum performance:

```bash
pip install tensorrt
python -m pip install --upgrade tensorrt
```

Then export model:

```python
from src.detection.detector import RoadHazardDetector
detector = RoadHazardDetector()
detector.model.export(format='engine')
```

This can give 2-3x speedup on NVIDIA GPUs!

## References

- CUDA Installation: https://docs.nvidia.com/cuda/cuda-installation-guide-windows/
- PyTorch Installation: https://pytorch.org/get-started/locally/
- NVIDIA cuDNN: https://developer.nvidia.com/cudnn
