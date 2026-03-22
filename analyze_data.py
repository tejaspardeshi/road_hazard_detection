"""
Post-Detection Analytics Script
Analyze collected detection data
"""

import json
import csv
from pathlib import Path
from collections import defaultdict
from datetime import datetime

def load_json_logs(log_file='data/logs/detections.json'):
    """Load JSON detection logs"""
    log_path = Path(log_file)
    if not log_path.exists():
        print(f"Log file not found: {log_file}")
        return None
    
    with open(log_path, 'r') as f:
        return json.load(f)

def load_csv_logs(log_file='data/logs/detections.csv'):
    """Load CSV detection logs"""
    log_path = Path(log_file)
    if not log_path.exists():
        print(f"Log file not found: {log_file}")
        return []
    
    data = []
    with open(log_path, 'r') as f:
        reader = csv.DictReader(f)
        data = list(reader)
    return data

def generate_statistics(log_data):
    """Generate statistics from JSON logs"""
    stats = {
        'total_frames': 0,
        'total_detections': 0,
        'class_distribution': defaultdict(int),
        'confidence_stats': defaultdict(list),
        'max_detections_per_frame': 0,
        'avg_detections_per_frame': 0,
    }
    
    for entry in log_data:
        stats['total_frames'] += 1
        total_dets = entry.get('total_detections', 0)
        stats['total_detections'] += total_dets
        stats['max_detections_per_frame'] = max(
            stats['max_detections_per_frame'], total_dets
        )
        
        for det in entry.get('detections', []):
            class_name = det.get('class')
            conf = float(det.get('confidence', 0))
            stats['class_distribution'][class_name] += 1
            stats['confidence_stats'][class_name].append(conf)
    
    if stats['total_frames'] > 0:
        stats['avg_detections_per_frame'] = (
            stats['total_detections'] / stats['total_frames']
        )
    
    return stats

def print_statistics(stats):
    """Print formatted statistics"""
    print("\n" + "="*60)
    print("Detection Statistics Report")
    print("="*60)
    
    print(f"\n📊 Overall Statistics:")
    print(f"  Total Frames Processed: {stats['total_frames']}")
    print(f"  Total Detections: {stats['total_detections']}")
    print(f"  Avg Detections/Frame: {stats['avg_detections_per_frame']:.2f}")
    print(f"  Max Detections/Frame: {stats['max_detections_per_frame']}")
    
    print(f"\n🎯 Class Distribution:")
    for class_name, count in sorted(
        stats['class_distribution'].items(),
        key=lambda x: x[1],
        reverse=True
    ):
        pct = (count / stats['total_detections'] * 100) if stats['total_detections'] > 0 else 0
        print(f"  {class_name:15} : {count:5} ({pct:5.1f}%)")
    
    print(f"\n📈 Confidence Statistics:")
    for class_name, confidences in sorted(stats['confidence_stats'].items()):
        if confidences:
            avg_conf = sum(confidences) / len(confidences)
            min_conf = min(confidences)
            max_conf = max(confidences)
            print(f"  {class_name:15} :")
            print(f"    Avg: {avg_conf:.3f} | Min: {min_conf:.3f} | Max: {max_conf:.3f}")
    
    print("\n" + "="*60)

def main():
    print("\n🔍 Road Hazard Detection - Data Analysis Tool\n")
    
    # Load JSON logs
    print("Loading detection logs...")
    log_data = load_json_logs()
    
    if log_data is None or len(log_data) == 0:
        print("No detection data found. Run the detection system first.")
        return
    
    # Generate statistics
    stats = generate_statistics(log_data)
    
    # Print statistics
    print_statistics(stats)
    
    # Save report
    report_path = Path('data/logs/detection_report.txt')
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_path, 'w') as f:
        f.write("Road Hazard Detection - Analysis Report\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write(f"Overall Statistics:\n")
        f.write(f"  Total Frames: {stats['total_frames']}\n")
        f.write(f"  Total Detections: {stats['total_detections']}\n")
        f.write(f"  Avg Detections/Frame: {stats['avg_detections_per_frame']:.2f}\n\n")
        
        f.write(f"Class Distribution:\n")
        for class_name, count in sorted(
            stats['class_distribution'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            pct = (count / stats['total_detections'] * 100) if stats['total_detections'] > 0 else 0
            f.write(f"  {class_name}: {count} ({pct:.1f}%)\n")
    
    print(f"\n✅ Report saved to: {report_path}")

if __name__ == '__main__':
    main()
