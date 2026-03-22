#!/usr/bin/env python
"""
Batch Processing Script - Process video files or image directories
"""

import logging
import cv2
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).parent))

from src.detection.detector import RoadHazardDetector
from src.alerts.alert_system import AlertSystem
from src.utils.data_logger import DataLogger
from config import *

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BatchProcessor:
    """Process video files or image directories"""
    
    def __init__(self, model_path=None):
        self.detector = RoadHazardDetector(
            model_path=model_path or MODEL_CONFIG['model_path'],
            conf_thresh=MODEL_CONFIG['confidence_threshold']
        )
        self.alert_system = AlertSystem()
        self.logger_obj = DataLogger()
    
    def process_video(self, video_path, output_path=None):
        """Process a video file"""
        logger.info(f"Processing video: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            logger.error(f"Could not open video: {video_path}")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(f"Video: {width}x{height} @ {fps} FPS, {total_frames} frames")
        
        # Setup output video if specified
        out = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        # Process frames
        frame_count = 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Detect
                annotated_frame, detections, _ = self.detector.detect(frame)
                
                # Alert
                alert_frame = self.alert_system.process_detections(
                    annotated_frame, detections
                )
                
                # Log
                self.logger_obj.log_frame_detections(alert_frame, detections)
                
                # Write output
                if out:
                    out.write(alert_frame)
                
                # Progress
                if frame_count % 100 == 0:
                    pct = (frame_count / total_frames * 100)
                    logger.info(f"Progress: {frame_count}/{total_frames} ({pct:.1f}%)")
        
        finally:
            cap.release()
            if out:
                out.release()
            logger.info(f"Processing complete: {frame_count} frames")
    
    def process_image_directory(self, image_dir):
        """Process all images in a directory"""
        image_dir = Path(image_dir)
        images = sorted(list(image_dir.glob('*.jpg')) + list(image_dir.glob('*.png')))
        
        logger.info(f"Found {len(images)} images")
        
        for idx, image_path in enumerate(images, 1):
            frame = cv2.imread(str(image_path))
            if frame is None:
                logger.warning(f"Could not read image: {image_path}")
                continue
            
            # Detect
            annotated_frame, detections, _ = self.detector.detect(frame)
            
            # Alert
            alert_frame = self.alert_system.process_detections(
                annotated_frame, detections
            )
            
            # Log
            self.logger_obj.log_frame_detections(alert_frame, detections)
            
            if idx % 10 == 0:
                logger.info(f"Processed {idx}/{len(images)} images")

def main():
    parser = argparse.ArgumentParser(description='Batch process video/images')
    parser.add_argument('input', type=str, help='Video file or image directory')
    parser.add_argument('--output', type=str, help='Output video file')
    parser.add_argument('--model', type=str, help='Model path')
    
    args = parser.parse_args()
    
    processor = BatchProcessor(model_path=args.model)
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        processor.process_video(str(input_path), args.output)
    elif input_path.is_dir():
        processor.process_image_directory(str(input_path))
    else:
        print(f"Error: {args.input} not found")

if __name__ == '__main__':
    main()
