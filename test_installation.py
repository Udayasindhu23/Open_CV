#!/usr/bin/env python3
"""
Test script to verify the Defect Detection System installation
"""

import sys
import importlib
import traceback

def test_import(module_name, package_name=None):
    """Test if a module can be imported"""
    try:
        if package_name:
            module = importlib.import_module(module_name, package_name)
        else:
            module = importlib.import_module(module_name)
        print(f"✅ {module_name}: {module.__version__ if hasattr(module, '__version__') else 'OK'}")
        return True
    except ImportError as e:
        print(f"❌ {module_name}: {e}")
        return False
    except Exception as e:
        print(f"⚠️  {module_name}: {e}")
        return False

def test_opencv_functionality():
    """Test OpenCV functionality"""
    try:
        import cv2
        import numpy as np
        
        # Test basic image operations
        test_image = np.zeros((100, 100, 3), dtype=np.uint8)
        
        # Test grayscale conversion
        gray = cv2.cvtColor(test_image, cv2.COLOR_BGR2GRAY)
        
        # Test Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Test Canny edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Test contour detection
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        print("✅ OpenCV functionality: All tests passed")
        return True
    except Exception as e:
        print(f"❌ OpenCV functionality: {e}")
        traceback.print_exc()
        return False

def test_webcam():
    """Test webcam availability"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print("✅ Webcam: Available and working")
                return True
            else:
                print("⚠️  Webcam: Available but cannot read frames")
                return False
        else:
            print("⚠️  Webcam: Not available")
            return False
    except Exception as e:
        print(f"❌ Webcam test: {e}")
        return False

def test_detection_system():
    """Test the detection system components"""
    try:
        # Test custom modules
        from utils.detection import DefectDetector
        from utils.visualization import VisualFeedback
        from utils.webcam import WebcamHandler
        from utils.reports import ReportGenerator
        
        # Test detector initialization
        detector = DefectDetector()
        print("✅ DefectDetector: Initialized successfully")
        
        # Test visualizer initialization
        visualizer = VisualFeedback()
        print("✅ VisualFeedback: Initialized successfully")
        
        # Test webcam handler initialization
        webcam_handler = WebcamHandler()
        print("✅ WebcamHandler: Initialized successfully")
        
        # Test report generator initialization
        report_generator = ReportGenerator()
        print("✅ ReportGenerator: Initialized successfully")
        
        return True
    except Exception as e:
        print(f"❌ Detection system: {e}")
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("🔍 Defect Detection System - Installation Test")
    print("=" * 60)
    
    # Test Python version
    python_version = sys.version_info
    if python_version >= (3, 8):
        print(f"✅ Python: {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"❌ Python: {python_version.major}.{python_version.minor}.{python_version.micro} (requires 3.8+)")
        return False
    
    print("\n📦 Testing required packages...")
    
    # Test required packages
    required_packages = [
        "streamlit",
        "cv2",
        "numpy", 
        "pandas",
        "matplotlib",
        "plotly",
        "PIL",
        "reportlab"
    ]
    
    package_results = []
    for package in required_packages:
        result = test_import(package)
        package_results.append(result)
    
    print("\n🔧 Testing OpenCV functionality...")
    opencv_result = test_opencv_functionality()
    
    print("\n📹 Testing webcam...")
    webcam_result = test_webcam()
    
    print("\n🤖 Testing detection system...")
    detection_result = test_detection_system()
    
    print("\n" + "=" * 60)
    print("📊 Test Results Summary:")
    
    all_packages_ok = all(package_results)
    overall_success = all_packages_ok and opencv_result and detection_result
    
    print(f"Required packages: {'✅ All OK' if all_packages_ok else '❌ Some missing'}")
    print(f"OpenCV functionality: {'✅ OK' if opencv_result else '❌ Failed'}")
    print(f"Webcam: {'✅ Available' if webcam_result else '⚠️  Not available'}")
    print(f"Detection system: {'✅ OK' if detection_result else '❌ Failed'}")
    
    if overall_success:
        print("\n🎉 Installation test PASSED! The system is ready to use.")
        print("🚀 Run 'python run.py' or 'streamlit run app.py' to start the application.")
    else:
        print("\n❌ Installation test FAILED! Please check the errors above.")
        print("💡 Try running: pip install -r requirements.txt")
    
    return overall_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
