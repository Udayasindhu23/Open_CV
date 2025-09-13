"""
Configuration settings for the Defect Detection System
"""

import os
from typing import Dict, Any

class Config:
    """Configuration class for the application"""
    
    # Application settings
    APP_NAME = "AI-Powered Defect Detection System"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # Streamlit settings
    STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
    STREAMLIT_HOST = os.getenv("STREAMLIT_HOST", "localhost")
    
    # Detection settings
    DEFAULT_DETECTION_METHOD = "Combined Approach"
    DEFAULT_SENSITIVITY = 0.5
    DEFAULT_THRESHOLD_LOW = 100
    DEFAULT_THRESHOLD_HIGH = 200
    
    # Image processing settings
    MAX_IMAGE_SIZE = (1920, 1080)  # Maximum image dimensions
    SUPPORTED_FORMATS = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    # Webcam settings
    WEBCAM_WIDTH = 640
    WEBCAM_HEIGHT = 480
    WEBCAM_FPS = 30
    WEBCAM_INDEX = 0  # Default camera index
    
    # Performance settings
    MAX_DETECTION_HISTORY = 1000  # Maximum number of detections to keep in memory
    FRAME_QUEUE_SIZE = 10  # Maximum frames in processing queue
    DETECTION_TIMEOUT = 30  # Timeout for detection operations (seconds)
    
    # Report settings
    PDF_REPORT_TITLE = "Defect Detection Report"
    CSV_EXPORT_ENABLED = True
    PDF_EXPORT_ENABLED = True
    
    # UI settings
    THEME = "dark"
    SIDEBAR_STATE = "expanded"
    PAGE_LAYOUT = "wide"
    
    # Logging settings
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "defect_detection.log")
    
    # Security settings
    ENABLE_FILE_UPLOAD = True
    ALLOWED_UPLOAD_DIRS = ["uploads/", "temp/"]
    
    @classmethod
    def get_detection_methods(cls) -> Dict[str, Dict[str, Any]]:
        """Get available detection methods with their configurations"""
        return {
            "Canny Edge Detection": {
                "description": "Detects sharp edges and boundaries",
                "best_for": ["cracks", "scratches", "sharp defects"],
                "parameters": ["threshold_low", "threshold_high", "sensitivity"],
                "default_sensitivity": 0.5
            },
            "Contour Analysis": {
                "description": "Analyzes shape irregularities",
                "best_for": ["surface defects", "shape anomalies"],
                "parameters": ["area_threshold", "circularity_threshold"],
                "default_sensitivity": 0.4
            },
            "Color-based Detection": {
                "description": "Detects color variations and discoloration",
                "best_for": ["stains", "discoloration", "color defects"],
                "parameters": ["color_ranges", "area_threshold"],
                "default_sensitivity": 0.6
            },
            "Blob Detection": {
                "description": "Detects circular and blob-like defects",
                "best_for": ["spots", "holes", "circular defects"],
                "parameters": ["area_range", "circularity", "convexity"],
                "default_sensitivity": 0.3
            },
            "Combined Approach": {
                "description": "Combines multiple detection methods",
                "best_for": ["comprehensive analysis", "high accuracy"],
                "parameters": ["method_weights", "sensitivity"],
                "default_sensitivity": 0.5
            }
        }
    
    @classmethod
    def get_severity_thresholds(cls) -> Dict[str, float]:
        """Get severity classification thresholds"""
        return {
            "minor": 2.0,
            "moderate": 10.0,
            "severe": 25.0,
            "critical": 50.0
        }
    
    @classmethod
    def get_color_scheme(cls) -> Dict[str, str]:
        """Get application color scheme"""
        return {
            "primary": "#667eea",
            "secondary": "#764ba2",
            "accent": "#f093fb",
            "success": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336",
            "info": "#2196f3",
            "background_dark": "#1a1a2e",
            "background_light": "#16213e",
            "text_light": "#ffffff",
            "text_muted": "#b0b0b0"
        }
    
    @classmethod
    def get_ui_config(cls) -> Dict[str, Any]:
        """Get UI configuration settings"""
        return {
            "page_config": {
                "page_title": cls.APP_NAME,
                "page_icon": "🔍",
                "layout": cls.PAGE_LAYOUT,
                "initial_sidebar_state": cls.SIDEBAR_STATE
            },
            "theme": {
                "primaryColor": cls.get_color_scheme()["primary"],
                "backgroundColor": cls.get_color_scheme()["background_dark"],
                "secondaryBackgroundColor": cls.get_color_scheme()["background_light"],
                "textColor": cls.get_color_scheme()["text_light"]
            }
        }

# Environment-specific configurations
class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    MAX_DETECTION_HISTORY = 100

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = "WARNING"
    MAX_DETECTION_HISTORY = 10000

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    MAX_DETECTION_HISTORY = 50
    WEBCAM_INDEX = None  # Disable webcam for testing

# Configuration factory
def get_config() -> Config:
    """Get configuration based on environment"""
    env = os.getenv("FLASK_ENV", "development").lower()
    
    if env == "production":
        return ProductionConfig()
    elif env == "testing":
        return TestingConfig()
    else:
        return DevelopmentConfig()
