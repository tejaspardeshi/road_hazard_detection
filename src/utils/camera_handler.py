"""
Camera Handler Module for Real-time Video Capture
"""

import cv2
import logging
from typing import Tuple
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CameraHandler:
    """Handle camera input and frame processing"""
    
    def __init__(self, camera_index: int = 0, 
                 frame_width: int = 640, 
                 frame_height: int = 480,
                 fps: int = 30):
        """
        Initialize camera handler
        
        Args:
            camera_index: Camera device index (0 = primary)
            frame_width: Target frame width
            frame_height: Target frame height
            fps: Target FPS
        """
        self.camera_index = camera_index
        self.target_width = frame_width
        self.target_height = frame_height
        self.target_fps = fps
        
        self.cap = None
        self.is_open = False
        self.frame_count = 0
        
        self._initialize_camera()
    
    def _initialize_camera(self):
        """Initialize camera capture"""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                raise Exception("Could not open camera")
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_height)
            self.cap.set(cv2.CAP_PROP_FPS, self.target_fps)
            
            # Get actual properties
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
            
            self.is_open = True
            logger.info(f"Camera initialized: {actual_width}x{actual_height} @ {actual_fps} FPS")
            
        except Exception as e:
            logger.error(f"Error initializing camera: {e}")
            raise
    
    def read_frame(self) -> Tuple[bool, np.ndarray]:
        """
        Read a frame from camera
        
        Returns:
            Tuple of (success, frame)
        """
        if not self.is_open or self.cap is None:
            return False, None
        
        ret, frame = self.cap.read()
        
        if ret:
            self.frame_count += 1
            
            # Resize to ensure consistent dimensions
            frame = cv2.resize(frame, (self.target_width, self.target_height))
        
        return ret, frame
    
    def get_frame_properties(self) -> dict:
        """Get current frame properties"""
        if not self.is_open or self.cap is None:
            return {}
        
        return {
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': self.cap.get(cv2.CAP_PROP_FPS),
            'total_frames': self.frame_count
        }
    
    def release(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            self.is_open = False
            logger.info(f"Camera released. Total frames captured: {self.frame_count}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()
    
    def is_camera_available(self) -> bool:
        """Check if camera is available"""
        return self.is_open
