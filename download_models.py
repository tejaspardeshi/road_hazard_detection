"""
Utility script to download and prepare YOLO models
"""

import logging
from pathlib import Path
from ultralytics import YOLO
import argparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def download_model(model_type: str = 'yolov8n', models_dir: str = 'models'):
    """Download YOLO model"""
    logger.info(f"Downloading {model_type} model...")
    
    models_path = Path(models_dir)
    models_path.mkdir(exist_ok=True)
    
    try:
        model = YOLO(f'{model_type}.pt')
        model.info()
        logger.info(f"Model {model_type} downloaded successfully!")
        return True
    except Exception as e:
        logger.error(f"Error downloading model: {e}")
        return False


def list_available_models():
    """List available YOLO models"""
    models = {
        'yolov8n': 'Nano (fastest, least accurate)',
        'yolov8s': 'Small',
        'yolov8m': 'Medium',
        'yolov8l': 'Large',
        'yolov8x': 'Extra Large (most accurate)',
    }
    
    print("\nAvailable YOLO Models:")
    print("-" * 50)
    for model, desc in models.items():
        print(f"  {model:15} - {desc}")
    print("-" * 50)
    print("Usage: python download_models.py --model yolov8n")


def main():
    parser = argparse.ArgumentParser(description='Download YOLO models')
    parser.add_argument('--model', type=str, default='yolov8n',
                       help='Model to download (yolov8n/s/m/l/x)')
    parser.add_argument('--list', action='store_true',
                       help='List available models')
    parser.add_argument('--all', action='store_true',
                       help='Download all models')
    
    args = parser.parse_args()
    
    if args.list:
        list_available_models()
        return
    
    if args.all:
        for model in ['yolov8n', 'yolov8s', 'yolov8m']:
            download_model(model)
    else:
        download_model(args.model)


if __name__ == '__main__':
    main()
