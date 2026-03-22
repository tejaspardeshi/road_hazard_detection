"""
Fine-tuning Module for Custom Model Training
Train YOLO model with collected data
"""

import logging
from pathlib import Path
from ultralytics import YOLO
import torch
from typing import Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelFineTuner:
    """Fine-tune YOLOv8 model with custom data"""
    
    def __init__(self, base_model: str = 'yolov8n.pt',
                 project_name: str = 'road_hazard_detection'):
        """
        Initialize fine-tuner
        
        Args:
            base_model: Base model to fine-tune
            project_name: Name of fine-tuning project
        """
        self.base_model_name = base_model
        self.project_name = project_name
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        try:
            self.model = YOLO(base_model)
            self.model.to(self.device)
            logger.info(f"Loaded base model: {base_model}")
            logger.info(f"Using device: {self.device}")
        except Exception as e:
            logger.error(f"Error loading base model: {e}")
            raise
    
    def prepare_dataset(self, data_yaml_path: str) -> bool:
        """
        Prepare dataset configuration file for training
        
        Args:
            data_yaml_path: Path to data.yaml file with dataset structure
            
        Returns:
            True if successful
        """
        data_path = Path(data_yaml_path)
        if not data_path.exists():
            logger.error(f"Data YAML file not found: {data_yaml_path}")
            return False
        
        logger.info(f"Using dataset configuration: {data_yaml_path}")
        return True
    
    def train(self, data_yaml: str, epochs: int = 50, 
             batch_size: int = 16, learning_rate: float = 0.001,
             imgsz: int = 640) -> Dict:
        """
        Fine-tune model with custom dataset
        
        Args:
            data_yaml: Path to data.yaml file
            epochs: Number of training epochs
            batch_size: Batch size for training
            learning_rate: Learning rate
            imgsz: Image size for training
            
        Returns:
            Training results dictionary
        """
        try:
            logger.info("Starting fine-tuning...")
            
            # Check if data.yaml exists
            if not Path(data_yaml).exists():
                logger.warning(f"Data file not found: {data_yaml}")
                logger.info("Create data.yaml with your dataset before fine-tuning")
                return {'error': 'Dataset not found'}
            
            # Train model
            results = self.model.train(
                data=data_yaml,
                epochs=epochs,
                imgsz=imgsz,
                batch=batch_size,
                lr0=learning_rate,
                device=self.device,
                project=f'runs/{self.project_name}',
                name='fine_tune',
                patience=10,
                save=True,
                device_ids=[0] if self.device == 'cuda' else None
            )
            
            logger.info(f"Fine-tuning completed!")
            
            return {
                'success': True,
                'results': results,
                'model_path': str(Path('runs') / self.project_name / 
                                 'fine_tune' / 'weights' / 'best.pt')
            }
            
        except Exception as e:
            logger.error(f"Error during fine-tuning: {e}")
            return {'error': str(e)}
    
    def validate(self, data_yaml: str) -> Dict:
        """
        Validate model on validation dataset
        
        Args:
            data_yaml: Path to data.yaml file
            
        Returns:
            Validation results
        """
        try:
            results = self.model.val(data=data_yaml)
            return {'success': True, 'results': results}
        except Exception as e:
            logger.error(f"Error during validation: {e}")
            return {'error': str(e)}
    
    def export_model(self, export_format: str = 'onnx', 
                    output_path: str = 'models/exported') -> str:
        """
        Export model to different formats
        
        Args:
            export_format: Format to export to (onnx, tensorrt, saved_model, etc.)
            output_path: Output directory path
            
        Returns:
            Path to exported model
        """
        try:
            output = self.model.export(format=export_format, 
                                      project=output_path)
            logger.info(f"Model exported to {export_format}: {output}")
            return str(output)
        except Exception as e:
            logger.error(f"Error exporting model: {e}")
            return None
    
    def save_model(self, save_path: str = 'models/custom_model.pt'):
        """Save trained model"""
        try:
            self.model.save(save_path)
            logger.info(f"Model saved to {save_path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")


class DatasetCreator:
    """Helper to create YOLO format dataset"""
    
    @staticmethod
    def create_data_yaml(dataset_dir: str, classes: list, 
                        output_path: str = 'data.yaml') -> bool:
        """
        Create data.yaml file for YOLO training
        
        Args:
            dataset_dir: Root directory of dataset
            classes: List of class names
            output_path: Output path for data.yaml
            
        Returns:
            True if successful
        """
        import yaml
        
        try:
            dataset_path = Path(dataset_dir)
            
            data_dict = {
                'path': str(dataset_path.absolute()),
                'train': 'images/train',
                'val': 'images/val',
                'test': 'images/test',
                'nc': len(classes),
                'names': {i: name for i, name in enumerate(classes)}
            }
            
            with open(output_path, 'w') as f:
                yaml.dump(data_dict, f, default_flow_style=False)
            
            logger.info(f"Created data.yaml at {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating data.yaml: {e}")
            return False
