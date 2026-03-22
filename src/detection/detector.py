"""
Real-time Object and Pothole Detection Module using YOLOv8
"""

import cv2
import numpy as np
from ultralytics import YOLO
import torch
import logging
from typing import Tuple, List, Dict
from datetime import datetime
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RoadHazardDetector:
    """Main detector class for potholes and road objects"""
    
    def __init__(self, model_path: str = 'models/yolov8n.pt', 
                 conf_thresh: float = 0.5, iou_thresh: float = 0.45):
        """
        Initialize the detector with YOLOv8 model
        
        Args:
            model_path: Path to YOLOv8 model weights
            conf_thresh: Confidence threshold for detections
            iou_thresh: IoU threshold for NMS
        """
        self.conf_thresh = conf_thresh
        self.iou_thresh = iou_thresh
        
        # Check GPU availability
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        logger.info(f"Using device: {self.device}")
        
        # Load YOLO model
        try:
            self.model = YOLO(model_path)
            self.model.to(self.device)
            logger.info(f"Loaded model from {model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
        
        # Class to detect (these will be filtered from COCO classes)
        self.target_classes = {
            0: 'person',
            1: 'bicycle',
            2: 'car',
            3: 'motorcycle',
            5: 'bus',
            7: 'truck',
            15: 'cat',
            16: 'dog',
        }
        
        self.detections_history = []
        
    def detect(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict], Dict]:
        """
        Perform detection on a single frame
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Tuple of (annotated_frame, detections, statistics)
        """
        h, w = frame.shape[:2]
        
        # Run inference
        try:
            results = self.model(frame, conf=self.conf_thresh, iou=self.iou_thresh)
        except Exception as e:
            logger.error(f"Error during inference: {e}")
            return frame, [], {'error': str(e)}
        
        detections = []
        annotated_frame = frame.copy()
        
        # Process detections
        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    
                    # Get class name
                    class_name = self.model.names[cls]
                    
                    detection = {
                        'class': class_name,
                        'confidence': conf,
                        'bbox': (x1, y1, x2, y2),
                        'center': ((x1 + x2) // 2, (y1 + y2) // 2),
                        'area': (x2 - x1) * (y2 - y1),
                        'timestamp': datetime.now()
                    }
                    detections.append(detection)
                    
                    # Draw bounding box
                    self._draw_box(annotated_frame, detection)
        
        # Calculate statistics
        stats = self._calculate_stats(detections)
        
        # Store in history
        self.detections_history.append({
            'timestamp': datetime.now(),
            'detections': detections,
            'stats': stats
        })
        
        return annotated_frame, detections, stats
    
    def _draw_box(self, frame: np.ndarray, detection: Dict) -> None:
        """Draw bounding box and label on frame"""
        x1, y1, x2, y2 = detection['bbox']
        class_name = detection['class']
        conf = detection['confidence']
        
        # Color based on class
        color_map = {
            'person': (0, 255, 0),  # Green
            'car': (255, 0, 0),  # Blue
            'truck': (255, 0, 0),  # Blue
            'bus': (255, 0, 0),  # Blue
            'motorcycle': (0, 165, 255),  # Orange
            'bicycle': (0, 165, 255),  # Orange
            'dog': (0, 255, 255),  # Cyan
            'cat': (0, 255, 255),  # Cyan
        }
        color = color_map.get(class_name, (0, 255, 0))
        
        # Draw rectangle
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Draw label
        label = f"{class_name} {conf:.2f}"
        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        cv2.rectangle(frame, (x1, y1 - 20), (x1 + text_size[0], y1), color, -1)
        cv2.putText(frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 
                    0.6, (255, 255, 255), 2)
    
    def _calculate_stats(self, detections: List[Dict]) -> Dict:
        """Calculate detection statistics"""
        stats = {
            'total_detections': len(detections),
            'by_class': {}
        }
        
        for det in detections:
            class_name = det['class']
            if class_name not in stats['by_class']:
                stats['by_class'][class_name] = 0
            stats['by_class'][class_name] += 1
        
        return stats
    
    def detect_potholes(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Specialized method for pothole detection
        Uses additional image processing techniques
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply morphological operations to find dark areas
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        
        # Threshold to find dark areas
        _, binary = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY_INV)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        potholes = []
        pothole_frame = frame.copy()
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:  # Minimum area threshold
                x, y, w, h = cv2.boundingRect(contour)
                
                # Verify it's pothole-like shape using contour moments
                if w > 10 and h > 10 and 0.5 < w / h < 2:
                    pothole = {
                        'class': 'pothole',
                        'confidence': 0.7,  # Estimated confidence
                        'bbox': (x, y, x + w, y + h),
                        'center': (x + w // 2, y + h // 2),
                        'area': area,
                        'timestamp': datetime.now()
                    }
                    potholes.append(pothole)
                    
                    # Draw pothole detection
                    cv2.rectangle(pothole_frame, (x, y), (x + w, y + h), 
                                (0, 0, 255), 2)
                    cv2.putText(pothole_frame, "Pothole", (x, y - 5),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
        return pothole_frame, potholes
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            'model_type': self.model.model_name,
            'device': self.device,
            'conf_threshold': self.conf_thresh,
            'iou_threshold': self.iou_thresh,
            'num_parameters': sum(p.numel() for p in self.model.parameters()),
        }
    
    def warm_up(self, frame_size: Tuple = (640, 480)):
        """Warm up the model with dummy inference"""
        dummy_frame = np.zeros((frame_size[1], frame_size[0], 3), dtype=np.uint8)
        _ = self.model(dummy_frame)
        logger.info("Model warmed up")
    
    def save_detection_data(self, save_path: str = 'data/logs/detections.log'):
        """Save detection history to file"""
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, 'a') as f:
            for entry in self.detections_history:
                f.write(f"\n{entry['timestamp']}: {entry['stats']}\n")
        self.detections_history = []
        logger.info(f"Saved detection data to {save_path}")
