#!/usr/bin/env python3
"""
Demo script for the AI-Powered Defect Detection System
Creates sample images and demonstrates detection capabilities
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
import os
from utils.detection import DefectDetector
from utils.visualization import VisualFeedback

def create_sample_images():
    """Create sample images with simulated defects"""
    images = {}
    
    # Create a clean surface
    clean_image = np.ones((400, 400, 3), dtype=np.uint8) * 128
    images['clean'] = clean_image
    
    # Create image with scratches
    scratch_image = clean_image.copy()
    cv2.line(scratch_image, (50, 50), (350, 350), (0, 0, 0), 3)
    cv2.line(scratch_image, (100, 200), (300, 200), (0, 0, 0), 2)
    images['scratches'] = scratch_image
    
    # Create image with spots/stains
    spot_image = clean_image.copy()
    cv2.circle(spot_image, (150, 150), 20, (50, 50, 50), -1)
    cv2.circle(spot_image, (250, 250), 15, (30, 30, 30), -1)
    cv2.circle(spot_image, (200, 100), 10, (40, 40, 40), -1)
    images['spots'] = spot_image
    
    # Create image with cracks
    crack_image = clean_image.copy()
    # Create irregular crack pattern
    points = np.array([[100, 100], [120, 120], [140, 110], [160, 130], [180, 125], [200, 140]], np.int32)
    cv2.polylines(crack_image, [points], False, (0, 0, 0), 2)
    cv2.line(crack_image, (150, 200), (250, 300), (0, 0, 0), 2)
    images['cracks'] = crack_image
    
    # Create image with color variations
    color_image = clean_image.copy()
    cv2.rectangle(color_image, (100, 100), (200, 200), (80, 80, 80), -1)
    cv2.rectangle(color_image, (250, 150), (350, 250), (60, 60, 60), -1)
    images['color_variations'] = color_image
    
    # Create image with multiple defects
    multi_image = clean_image.copy()
    # Add scratches
    cv2.line(multi_image, (50, 50), (150, 150), (0, 0, 0), 2)
    # Add spots
    cv2.circle(multi_image, (200, 200), 15, (40, 40, 40), -1)
    # Add cracks
    cv2.line(multi_image, (100, 300), (300, 300), (0, 0, 0), 2)
    # Add color variation
    cv2.rectangle(multi_image, (300, 100), (350, 150), (70, 70, 70), -1)
    images['multiple_defects'] = multi_image
    
    return images

def run_detection_demo():
    """Run detection demo on sample images"""
    print("🔍 AI-Powered Defect Detection System - Demo")
    print("=" * 60)
    
    # Create sample images
    print("📸 Creating sample images...")
    sample_images = create_sample_images()
    
    # Initialize detector and visualizer
    detector = DefectDetector()
    visualizer = VisualFeedback()
    
    # Create output directory
    os.makedirs("demo_output", exist_ok=True)
    
    # Test different detection methods
    methods = ["Canny Edge Detection", "Contour Analysis", "Color-based Detection", "Combined Approach"]
    
    results = {}
    
    for method in methods:
        print(f"\n🔧 Testing {method}...")
        detector.update_settings({'method': method, 'learning_mode': True})
        
        method_results = {}
        
        for image_name, image in sample_images.items():
            print(f"  Processing {image_name}...")
            
            # Perform detection
            result = detector.detect_defects(image)
            
            # Save results
            method_results[image_name] = result
            
            # Create comparison visualization
            if result['processed_image'] is not None:
                comparison = visualizer.create_comparison_view(image, result['processed_image'])
                
                # Save comparison image
                output_path = f"demo_output/{method.replace(' ', '_')}_{image_name}_comparison.png"
                cv2.imwrite(output_path, cv2.cvtColor(comparison, cv2.COLOR_RGB2BGR))
                
                print(f"    Defect Score: {result['defect_score']:.2f}%")
                print(f"    Status: {result['status']}")
                print(f"    Defect Count: {result['defect_count']}")
                print(f"    Saved: {output_path}")
        
        results[method] = method_results
    
    # Generate summary report
    print("\n📊 Generating summary report...")
    generate_demo_report(results, sample_images)
    
    print("\n✅ Demo completed! Check the 'demo_output' folder for results.")
    print("🚀 Run 'streamlit run app.py' to try the interactive interface.")

def generate_demo_report(results, sample_images):
    """Generate a summary report of the demo results"""
    report_path = "demo_output/demo_report.txt"
    
    with open(report_path, 'w') as f:
        f.write("AI-Powered Defect Detection System - Demo Report\n")
        f.write("=" * 60 + "\n\n")
        
        for method, method_results in results.items():
            f.write(f"Detection Method: {method}\n")
            f.write("-" * 40 + "\n")
            
            for image_name, result in method_results.items():
                f.write(f"  Image: {image_name}\n")
                f.write(f"    Defect Score: {result['defect_score']:.2f}%\n")
                f.write(f"    Status: {result['status']}\n")
                f.write(f"    Defect Count: {result['defect_count']}\n")
                f.write(f"    Confidence: {result['confidence']:.2f}%\n")
                
                if result.get('detection_steps'):
                    f.write("    Detection Steps:\n")
                    for step in result['detection_steps']:
                        f.write(f"      - {step['step']}: {step['description']}\n")
                f.write("\n")
            
            f.write("\n")
        
        # Summary statistics
        f.write("Summary Statistics\n")
        f.write("-" * 40 + "\n")
        
        for method, method_results in results.items():
            scores = [result['defect_score'] for result in method_results.values()]
            avg_score = np.mean(scores)
            f.write(f"{method}: Average Defect Score = {avg_score:.2f}%\n")
    
    print(f"📄 Report saved: {report_path}")

def create_performance_chart():
    """Create a performance comparison chart"""
    # This would create a chart comparing different methods
    # For now, just create a simple text summary
    pass

if __name__ == "__main__":
    try:
        run_detection_demo()
    except KeyboardInterrupt:
        print("\n👋 Demo stopped by user")
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
