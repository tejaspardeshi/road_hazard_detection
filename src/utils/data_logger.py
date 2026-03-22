"""
Data Logging Module for Training Data Collection
Logs detections and frames for future model training
"""

import cv2
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import os
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLogger:
    """Log detection data and frames for training"""
    
    def __init__(self, log_dir: str = 'data/logs', 
                 save_images: bool = True):
        """
        Initialize data logger
        
        Args:
            log_dir: Directory to save logs
            save_images: Whether to save frames with detections
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.save_images = save_images
        
        self.image_dir = self.log_dir / 'images'
        if self.save_images:
            self.image_dir.mkdir(exist_ok=True)
        
        self.json_log_file = self.log_dir / 'detections.json'
        self.csv_log_file = self.log_dir / 'detections.csv'
        
        # Initialize CSV file with headers
        self._init_csv()
        
        self.frame_count = 0
        self.detection_count = 0
    
    def _init_csv(self):
        """Initialize CSV file with headers"""
        csv_path = self.csv_log_file
        if not csv_path.exists():
            with open(csv_path, 'w') as f:
                headers = ['timestamp', 'frame_id', 'class', 'confidence',
                          'x1', 'y1', 'x2', 'y2', 'area']
                f.write(','.join(headers) + '\n')
    
    def log_frame_detections(self, frame: np.ndarray, 
                            detections: List[Dict],
                            save_frame: bool = False) -> Dict:
        """
        Log detections from a frame
        
        Args:
            frame: Input frame
            detections: List of detections
            save_frame: Whether to save the frame
            
        Returns:
            Log entry dictionary
        """
        self.frame_count += 1
        self.detection_count += len(detections)
        
        timestamp = datetime.now().isoformat()
        log_entry = {
            'timestamp': timestamp,
            'frame_id': self.frame_count,
            'total_detections': len(detections),
            'detections': []
        }
        
        # Save frame if needed
        if save_frame and self.save_images and len(detections) > 0:
            frame_path = self.image_dir / f"frame_{self.frame_count}.jpg"
            cv2.imwrite(str(frame_path), frame)
            log_entry['frame_path'] = str(frame_path)
        
        # Log each detection
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            det_entry = {
                'class': det['class'],
                'confidence': float(det['confidence']),
                'bbox': [x1, y1, x2, y2],
                'area': det['area']
            }
            log_entry['detections'].append(det_entry)
            
            # Append to CSV
            self._append_to_csv(timestamp, self.frame_count, det)
        
        # Append to JSON
        self._append_to_json(log_entry)
        
        return log_entry
    
    def _append_to_json(self, log_entry: Dict):
        """Append entry to JSON log file"""
        try:
            # Try to read existing data
            if self.json_log_file.exists():
                with open(self.json_log_file, 'r') as f:
                    data = json.load(f)
            else:
                data = []
            
            data.append(log_entry)
            
            with open(self.json_log_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error appending to JSON log: {e}")
    
    def _append_to_csv(self, timestamp: str, frame_id: int, detection: Dict):
        """Append detection to CSV file"""
        try:
            x1, y1, x2, y2 = detection['bbox']
            row = [
                timestamp,
                str(frame_id),
                detection['class'],
                f"{detection['confidence']:.4f}",
                str(x1),
                str(y1),
                str(x2),
                str(y2),
                str(detection['area'])
            ]
            
            with open(self.csv_log_file, 'a') as f:
                f.write(','.join(row) + '\n')
        except Exception as e:
            logger.error(f"Error appending to CSV log: {e}")
    
    def get_statistics(self) -> Dict:
        """Get logging statistics"""
        return {
            'total_frames': self.frame_count,
            'total_detections': self.detection_count,
            'avg_detections_per_frame': (
                self.detection_count / self.frame_count 
                if self.frame_count > 0 else 0
            ),
            'log_directory': str(self.log_dir),
            'image_directory': str(self.image_dir) if self.save_images else None
        }
    
    def create_training_dataset_summary(self) -> Dict:
        """Create summary of collected training data"""
        summary = {
            'total_frames': self.frame_count,
            'total_annotations': self.detection_count,
            'class_distribution': {},
            'log_directory': str(self.log_dir)
        }
        
        # Count classes
        try:
            with open(self.csv_log_file, 'r') as f:
                lines = f.readlines()[1:]  # Skip header
                for line in lines:
                    parts = line.strip().split(',')
                    if len(parts) >= 3:
                        class_name = parts[2]
                        if class_name not in summary['class_distribution']:
                            summary['class_distribution'][class_name] = 0
                        summary['class_distribution'][class_name] += 1
        except Exception as e:
            logger.error(f"Error reading CSV: {e}")
        
        return summary
