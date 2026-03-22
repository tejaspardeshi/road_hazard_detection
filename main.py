"""
Main Application for Road Hazard Detection System
Real-time pothole and object detection with alerts
"""

import cv2
import logging
import sys
import time
from pathlib import Path
from datetime import datetime
import argparse
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.detection.detector import RoadHazardDetector
from src.alerts.alert_system import AlertSystem
from src.utils.camera_handler import CameraHandler
from src.utils.data_logger import DataLogger
from config import *

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RoadHazardDetectionSystem:
    """Main application for road hazard detection"""
    
    def __init__(self, model_path: str = None, enable_logging: bool = True):
        """
        Initialize the detection system
        
        Args:
            model_path: Path to YOLO model (default from config)
            enable_logging: Enable/disable data logging
        """
        self.model_path = model_path or MODEL_CONFIG['model_path']
        self.enable_logging = enable_logging
        
        logger.info("Initializing Road Hazard Detection System...")
        
        try:
            # Initialize detector
            logger.info(f"Loading model from {self.model_path}...")
            self.detector = RoadHazardDetector(
                model_path=self.model_path,
                conf_thresh=MODEL_CONFIG['confidence_threshold'],
                iou_thresh=MODEL_CONFIG['iou_threshold']
            )
            
            # Initialize alert system
            self.alert_system = AlertSystem(
                enable_audio=ALERT_CONFIG['enable_audio_alert'],
                enable_visual=ALERT_CONFIG['enable_visual_alert']
            )
            
            # Initialize camera
            self.camera = CameraHandler(
                camera_index=CAMERA_CONFIG['camera_index'],
                frame_width=CAMERA_CONFIG['frame_width'],
                frame_height=CAMERA_CONFIG['frame_height'],
                fps=CAMERA_CONFIG['fps']
            )
            
            # Initialize data logger if enabled
            self.logger_obj = None
            if self.enable_logging:
                self.logger_obj = DataLogger(
                    log_dir=LOGGING_CONFIG['log_directory'],
                    save_images=LOGGING_CONFIG['save_frames']
                )
            
            # Warm up model
            logger.info("Warming up model...")
            self.detector.warm_up((CAMERA_CONFIG['frame_width'], 
                                  CAMERA_CONFIG['frame_height']))
            
            logger.info("System initialization complete!")
            
        except Exception as e:
            logger.error(f"Error initializing system: {e}")
            raise
    
    def display_info_panel(self, frame: np.ndarray, fps: float, 
                          detections: list, alert_summary: dict) -> np.ndarray:
        """Add information panel to frame"""
        h, w = frame.shape[:2]
        
        # Semi-transparent overlay at bottom
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, h - 120), (w, h), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Info text
        info_lines = [
            f"FPS: {fps:.1f}",
            f"Detections: {len(detections)}",
            f"High Priority: {alert_summary.get('high_priority', 0)}",
            f"Medium Priority: {alert_summary.get('medium_priority', 0)}"
        ]
        
        y_offset = h - 95
        for i, line in enumerate(info_lines):
            cv2.putText(frame, line, (10, y_offset + i * 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Add header info
        header_text = f"Road Hazard Detection System - {datetime.now().strftime('%H:%M:%S')}"
        cv2.putText(frame, header_text, (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        return frame
    
    def run(self, stream_source: str = None, headless: bool = False):
        """
        Run the detection system
        
        Args:
            stream_source: Camera index or video file path (default: webcam)
            headless: Run without display window
        """
        logger.info("Starting detection system...")
        
        frame_count = 0
        fps_counter = 0
        start_time = time.time()
        
        try:
            while True:
                # Read frame
                ret, frame = self.camera.read_frame()
                
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    break
                
                frame_count += 1
                
                # Run detection
                annotated_frame, detections, stats = self.detector.detect(frame)
                
                # Process alerts
                alert_frame = self.alert_system.process_detections(
                    annotated_frame, detections
                )
                
                # Get alert summary
                alert_summary = self.alert_system.create_alert_summary(detections)
                
                # Log data if enabled
                if self.enable_logging and self.logger_obj:
                    save_frame = (frame_count % 10 == 0)  # Save every 10th frame
                    self.logger_obj.log_frame_detections(
                        alert_frame, detections, save_frame=save_frame
                    )
                
                # Calculate FPS
                fps_counter += 1
                elapsed = time.time() - start_time
                if elapsed > 1:
                    fps = fps_counter / elapsed
                    fps_counter = 0
                    start_time = time.time()
                else:
                    fps = 0
                
                # Add info panel
                final_frame = self.display_info_panel(
                    alert_frame, fps, detections, alert_summary
                )
                
                # Display frame if not headless
                if not headless:
                    cv2.imshow('Road Hazard Detection', final_frame)
                
                # Key handling
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    logger.info("Quitting...")
                    break
                elif key == ord('s'):  # Save current frame
                    save_path = f"data/logs/screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    cv2.imwrite(save_path, final_frame)
                    logger.info(f"Screenshot saved: {save_path}")
                elif key == ord('r'):  # Reset stats
                    logger.info("Resetting detection statistics...")
                
                # Log every 100 frames
                if frame_count % 100 == 0:
                    logger.info(f"Frame {frame_count}: {stats['total_detections']} "
                              f"detections | {alert_summary.get('high_priority', 0)} high priority")
        
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        
        except Exception as e:
            logger.error(f"Error during execution: {e}", exc_info=True)
        
        finally:
            # Cleanup
            logger.info("Shutting down...")
            self.camera.release()
            cv2.destroyAllWindows()
            
            # Print final statistics
            if self.enable_logging and self.logger_obj:
                stats = self.logger_obj.get_statistics()
                logger.info("=== Detection Statistics ===")
                logger.info(f"Total frames processed: {stats['total_frames']}")
                logger.info(f"Total detections: {stats['total_detections']}")
                logger.info(f"Average detections/frame: {stats['avg_detections_per_frame']:.2f}")
                logger.info(f"Logs saved to: {stats['log_directory']}")
    
    def print_system_info(self):
        """Print system information"""
        print("\n" + "="*60)
        print("Road Hazard Detection System - System Information")
        print("="*60)
        
        # Model info
        model_info = self.detector.get_model_info()
        print("\n[Model Information]")
        print(f"  Model: {model_info['model_type']}")
        print(f"  Device: {model_info['device']}")
        print(f"  Parameters: {model_info['num_parameters']:,}")
        print(f"  Confidence Threshold: {model_info['conf_threshold']}")
        
        # Camera info
        camera_info = self.camera.get_frame_properties()
        print("\n[Camera Configuration]")
        print(f"  Resolution: {camera_info['width']}x{camera_info['height']}")
        print(f"  FPS: {camera_info['fps']}")
        
        # Logging info
        if self.enable_logging and self.logger_obj:
            log_stats = self.logger_obj.get_statistics()
            print("\n[Logging Configuration]")
            print(f"  Enabled: Yes")
            print(f"  Log Directory: {log_stats['log_directory']}")
        else:
            print("\n[Logging Configuration]")
            print(f"  Enabled: No")
        
        print("\n" + "="*60)
        print("Controls:")
        print("  'q' - Quit application")
        print("  's' - Save screenshot")
        print("="*60 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Road Hazard Detection System'
    )
    parser.add_argument('--model', type=str, default=None,
                       help='Path to YOLO model (default: from config)')
    parser.add_argument('--no-logging', action='store_true',
                       help='Disable data logging')
    parser.add_argument('--headless', action='store_true',
                       help='Run without display window')
    parser.add_argument('--info', action='store_true',
                       help='Print system info and exit')
    
    args = parser.parse_args()
    
    try:
        # Create system
        system = RoadHazardDetectionSystem(
            model_path=args.model,
            enable_logging=not args.no_logging
        )
        
        # Print system info
        system.print_system_info()
        
        if args.info:
            return
        
        # Run detection
        system.run(headless=args.headless)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
