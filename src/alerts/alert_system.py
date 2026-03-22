"""
Alert System for Road Hazard Detection
Provides visual and audio alerts
"""

import cv2
import numpy as np
import winsound
import threading
from datetime import datetime, timedelta
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertSystem:
    """Handle visual and audio alerts for detected hazards"""
    
    def __init__(self, enable_audio: bool = True, enable_visual: bool = True):
        """
        Initialize alert system
        
        Args:
            enable_audio: Enable audio alerts
            enable_visual: Enable visual alerts
        """
        self.enable_audio = enable_audio
        self.enable_visual = enable_visual
        self.last_alert_time = {}
        self.alert_cooldown = 1  # seconds between same alerts
        
        # Priority levels for different hazards
        self.hazard_priority = {
            'pothole': ('HIGH', (0, 0, 255)),  # Red
            'person': ('HIGH', (0, 255, 0)),  # Green
            'animal': ('HIGH', (0, 255, 100)),  # Orange
            'motorcycle': ('MEDIUM', (0, 165, 255)),  # Orange
            'bicycle': ('MEDIUM', (0, 165, 255)),
            'vehicle': ('MEDIUM', (255, 0, 0)),  # Blue
        }
    
    def process_detections(self, frame: np.ndarray, 
                          detections: List[Dict]) -> np.ndarray:
        """
        Process detections and add visual alerts to frame
        
        Args:
            frame: Input frame
            detections: List of detection dictionaries
            
        Returns:
            Frame with visual alerts
        """
        alert_frame = frame.copy()
        current_time = datetime.now()
        high_priority_alerts = []
        
        for detection in detections:
            class_name = detection['class']
            confidence = detection['confidence']
            priority, color = self.hazard_priority.get(
                class_name, ('LOW', (0, 255, 0))
            )
            
            # Check if alert is needed (respect cooldown)
            should_alert = self._should_alert(class_name, current_time)
            
            if should_alert:
                # Audio alert
                if self.enable_audio:
                    self._play_audio_alert(class_name, priority)
                
                high_priority_alerts.append({
                    'class': class_name,
                    'priority': priority,
                    'confidence': confidence
                })
            
            # Visual alert on frame
            if self.enable_visual:
                alert_frame = self._draw_alert(alert_frame, detection, 
                                              priority, color)
        
        # Add alert banner at top if critical alerts
        if high_priority_alerts:
            alert_frame = self._draw_alert_banner(alert_frame, 
                                                  high_priority_alerts)
        
        return alert_frame
    
    def _should_alert(self, hazard_class: str, current_time: datetime) -> bool:
        """Check if enough time has passed since last alert for this hazard"""
        if hazard_class not in self.last_alert_time:
            self.last_alert_time[hazard_class] = current_time
            return True
        
        time_diff = (current_time - self.last_alert_time[hazard_class]).total_seconds()
        if time_diff > self.alert_cooldown:
            self.last_alert_time[hazard_class] = current_time
            return True
        
        return False
    
    def _play_audio_alert(self, hazard_class: str, priority: str):
        """Play audio alert in background thread"""
        if hazard_class == 'pothole':
            frequency = 1000
            duration = 200
        elif priority == 'HIGH':
            frequency = 800
            duration = 300
        else:
            frequency = 600
            duration = 150
        
        # Play alert in thread to not block main loop
        thread = threading.Thread(
            target=lambda: winsound.Beep(frequency, duration),
            daemon=True
        )
        thread.start()
    
    def _draw_alert(self, frame: np.ndarray, detection: Dict, 
                    priority: str, color: tuple) -> np.ndarray:
        """Draw visual alert for a single detection"""
        x1, y1, x2, y2 = detection['bbox']
        conf = detection['confidence']
        class_name = detection['class']
        
        # Draw thick border for high priority
        thickness = 3 if priority == 'HIGH' else 2
        
        # Draw main bounding box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
        
        # Draw filled label background
        label = f"{class_name} {conf:.2f} [{priority}]"
        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        
        # Red background for high priority
        label_bg_color = (0, 0, 255) if priority == 'HIGH' else color
        cv2.rectangle(frame, (x1, y1 - 25), (x1 + text_size[0] + 5, y1 + 5),
                     label_bg_color, -1)
        cv2.putText(frame, label, (x1 + 2, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw corner triangles for high priority
        if priority == 'HIGH':
            corner_size = 15
            # Top-left
            cv2.line(frame, (x1, y1), (x1 + corner_size, y1), color, 3)
            cv2.line(frame, (x1, y1), (x1, y1 + corner_size), color, 3)
            # Bottom-right
            cv2.line(frame, (x2, y2), (x2 - corner_size, y2), color, 3)
            cv2.line(frame, (x2, y2), (x2, y2 - corner_size), color, 3)
        
        return frame
    
    def _draw_alert_banner(self, frame: np.ndarray, 
                          alerts: List[Dict]) -> np.ndarray:
        """Draw alert banner at top of frame"""
        h, w = frame.shape[:2]
        
        # Create red banner for high priority alerts
        banner_height = 40
        cv2.rectangle(frame, (0, 0), (w, banner_height), (0, 0, 255), -1)
        
        # Build alert text
        alert_text = "⚠ ALERTS: " + ", ".join([f"{a['class']}" for a in alerts])
        text_size = cv2.getTextSize(alert_text, cv2.FONT_HERSHEY_SIMPLEX, 
                                   0.8, 2)[0]
        
        # Center text
        x = (w - text_size[0]) // 2
        cv2.putText(frame, alert_text, (x, 28), cv2.FONT_HERSHEY_SIMPLEX,
                   0.8, (0, 255, 255), 2)
        
        return frame
    
    def add_status_info(self, frame: np.ndarray, fps: float, 
                       detection_count: int) -> np.ndarray:
        """Add status information to frame"""
        h, w = frame.shape[:2]
        status_frame = frame.copy()
        
        # FPS and detections info
        info_text = f"FPS: {fps:.1f} | Detections: {detection_count}"
        cv2.putText(status_frame, info_text, (10, h - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return status_frame
    
    def create_alert_summary(self, detections: List[Dict]) -> Dict:
        """Create summary of detected hazards"""
        summary = {
            'total_hazards': len(detections),
            'high_priority': 0,
            'medium_priority': 0,
            'by_class': {}
        }
        
        for detection in detections:
            class_name = detection['class']
            priority, _ = self.hazard_priority.get(class_name, ('LOW', (0, 255, 0)))
            
            if priority == 'HIGH':
                summary['high_priority'] += 1
            elif priority == 'MEDIUM':
                summary['medium_priority'] += 1
            
            if class_name not in summary['by_class']:
                summary['by_class'][class_name] = 0
            summary['by_class'][class_name] += 1
        
        return summary
