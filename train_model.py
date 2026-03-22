"""
Training script for fine-tuning the detection model
Usage: python train_model.py --data data.yaml --epochs 50
"""

import logging
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.training.fine_tune import ModelFineTuner, DatasetCreator
from config import TRAINING_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_sample_dataset_structure():
    """Create sample dataset structure for training"""
    logger.info("Creating sample dataset structure...")
    
    base_path = Path('data/training_data')
    base_path.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    for split in ['train', 'val', 'test']:
        (base_path / 'images' / split).mkdir(parents=True, exist_ok=True)
        (base_path / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Dataset structure created at {base_path}")
    logger.info("Next steps:")
    logger.info("1. Add your annotated images to images/{train,val,test}/")
    logger.info("2. Add corresponding YOLO format labels to labels/{train,val,test}/")
    logger.info("3. Run: python train_model.py --data data.yaml --epochs 50")
    
    return base_path


def main():
    parser = argparse.ArgumentParser(description='Fine-tune YOLO model for road hazard detection')
    parser.add_argument('--data', type=str, default='data.yaml',
                       help='Path to data.yaml file')
    parser.add_argument('--epochs', type=int, default=TRAINING_CONFIG['epochs'],
                       help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=TRAINING_CONFIG['batch_size'],
                       help='Batch size')
    parser.add_argument('--lr', type=float, default=TRAINING_CONFIG['learning_rate'],
                       help='Learning rate')
    parser.add_argument('--model', type=str, default='yolov8n.pt',
                       help='Base model to fine-tune')
    parser.add_argument('--setup-only', action='store_true',
                       help='Only create dataset structure')
    
    args = parser.parse_args()
    
    try:
        # Create dataset structure if needed
        if args.setup_only:
            create_sample_dataset_structure()
            return
        
        # Check if data.yaml exists
        data_path = Path(args.data)
        if not data_path.exists():
            logger.warning(f"Dataset configuration file not found: {args.data}")
            logger.info("Creating sample dataset structure...")
            create_sample_dataset_structure()
            logger.info("Please prepare your dataset and create data.yaml")
            return
        
        # Initialize fine-tuner
        logger.info(f"Initializing fine-tuner with base model: {args.model}")
        fine_tuner = ModelFineTuner(base_model=args.model)
        
        # Check dataset
        if not fine_tuner.prepare_dataset(args.data):
            logger.error("Failed to prepare dataset")
            return
        
        # Train model
        logger.info("Starting fine-tuning...")
        results = fine_tuner.train(
            data_yaml=args.data,
            epochs=args.epochs,
            batch_size=args.batch_size,
            learning_rate=args.lr
        )
        
        if 'error' in results:
            logger.error(f"Training failed: {results['error']}")
            return
        
        logger.info("Fine-tuning completed!")
        if 'model_path' in results:
            logger.info(f"Best model saved to: {results['model_path']}")
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
