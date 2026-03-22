"""
Installation Verification Script
Check if all dependencies are installed correctly
"""

import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} - Requires 3.8+")
        return False

def check_package(package_name, import_name=None):
    """Check if package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✅ {package_name} - OK")
        return True
    except ImportError:
        print(f"❌ {package_name} - NOT FOUND")
        return False

def check_gpu():
    """Check GPU availability"""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ GPU: {torch.cuda.get_device_name(0)} - AVAILABLE")
            print(f"   CUDA Version: {torch.version.cuda}")
            return True
        else:
            print("⚠️  GPU: Not available (CPU mode)")
            return False
    except:
        print("⚠️  GPU: Could not detect")
        return False

def check_model_files():
    """Check if model files exist"""
    models_dir = Path('models')
    if not models_dir.exists():
        print("⚠️  Models directory not found")
        return False
    
    models = list(models_dir.glob('*.pt'))
    if models:
        print(f"✅ Model files found:")
        for model in models:
            size_mb = model.stat().st_size / (1024 * 1024)
            print(f"   - {model.name} ({size_mb:.1f} MB)")
        return True
    else:
        print("⚠️  No model files found")
        print("   Run: python download_models.py --model yolov8m")
        return False

def check_camera():
    """Check camera availability"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            fps = cap.get(cv2.CAP_PROP_FPS)
            cap.release()
            print(f"✅ Camera: Available ({int(width)}x{int(height)} @ {int(fps)} FPS)")
            return True
        else:
            print("❌ Camera: Not accessible")
            return False
    except:
        print("⚠️  Camera: Could not check")
        return False

def main():
    print("\n" + "="*60)
    print("Road Hazard Detection System - Installation Check")
    print("="*60 + "\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Core Libraries", lambda: check_package("numpy")),
        ("OpenCV", lambda: check_package("cv2", "cv2")),
        ("PyTorch", lambda: check_package("torch")),
        ("YOLO (Ultralytics)", lambda: check_package("ultralytics")),
        ("Pandas", lambda: check_package("pandas")),
        ("GPU Support", check_gpu),
        ("Camera", check_camera),
        ("Model Files", check_model_files),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"[{name}]")
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"⚠️  Error checking {name}: {e}")
            results.append((name, False))
        print()
    
    # Summary
    print("="*60)
    print("Summary:")
    print("="*60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print("="*60)
    
    if passed == total:
        print("\n✅ All checks passed! Ready to run:")
        print("   python main.py")
        return 0
    else:
        print(f"\n⚠️  {total - passed} checks failed. See details above.")
        print("\nCommon fixes:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Download model: python download_models.py --model yolov8m")
        print("3. For GPU: Follow CUDA_SETUP.md")
        return 1

if __name__ == '__main__':
    sys.exit(main())
