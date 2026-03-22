# Quick Start Guide

## 5-Minute Setup

### 1. Create Virtual Environment & Install

```bash
cd d:\New\ p\road_hazard_detection

# Windows
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Download Model

```bash
python download_models.py --model yolov8n
```

### 3. Run System

```bash
python main.py
```

### 4. Control Keys

- **q** = Quit
- **s** = Save screenshot

---

## System Check

```bash
python main.py --info
```

---

## Common Errors & Fixes

| Error                 | Solution                                       |
| --------------------- | ---------------------------------------------- |
| `ModuleNotFoundError` | Run: `pip install -r requirements.txt`         |
| Camera not found      | `python main.py` (default camera)              |
| Low FPS               | Edit config.py: reduce resolution, use yolov8n |
| GPU not detected      | Install CUDA 11.8+                             |

---

## Next Steps

1. **Fine-tune model**: `python train_model.py --setup-only`
2. **Customize alerts**: Edit `ALERT_CONFIG` in config.py
3. **Change model**: `python main.py --model models/yolov8s.pt`
4. **Disable logging**: `python main.py --no-logging`

---

For detailed guide, see **README.md**
