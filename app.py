"""
AI-Powered Defect Detection with Real-Time Visual Feedback
Main Streamlit Application
"""

import streamlit as st
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import io
import base64
from datetime import datetime
import os
import json

# Import custom modules
from utils.detection import DefectDetector
from utils.visualization import VisualFeedback
from utils.reports import ReportGenerator
from utils.webcam import WebcamHandler

# Page configuration
st.set_page_config(
    page_title="AI Defect Detection System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    .upload-section {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 2rem;
        border: 2px dashed rgba(255, 255, 255, 0.3);
        text-align: center;
        margin: 1rem 0;
    }
    
    .detection-result {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Initialize session state
    if 'detection_history' not in st.session_state:
        st.session_state.detection_history = []
    if 'detector' not in st.session_state:
        st.session_state.detector = DefectDetector()
    if 'visualizer' not in st.session_state:
        st.session_state.visualizer = VisualFeedback()
    if 'report_generator' not in st.session_state:
        st.session_state.report_generator = ReportGenerator()
    if 'webcam_handler' not in st.session_state:
        st.session_state.webcam_handler = WebcamHandler()

    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🔍 AI-Powered Defect Detection System</h1>
        <p>Advanced Computer Vision with Real-Time Visual Feedback</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar configuration
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        
        # Detection method selection
        detection_method = st.selectbox(
            "Detection Method",
            ["Canny Edge Detection", "Contour Analysis", "Color-based Detection", "Blob Detection", "Combined Approach"],
            help="Choose the defect detection algorithm"
        )
        
        # Sensitivity settings
        sensitivity = st.slider("Detection Sensitivity", 0.1, 1.0, 0.5, 0.1)
        
        # Threshold settings
        threshold_low = st.slider("Lower Threshold", 50, 200, 100)
        threshold_high = st.slider("Upper Threshold", 100, 300, 200)
        
        # Learning mode toggle
        learning_mode = st.checkbox("🧠 Learning Mode", help="Show step-by-step detection process")
        
        # Update detector settings
        st.session_state.detector.update_settings({
            'method': detection_method,
            'sensitivity': sensitivity,
            'threshold_low': threshold_low,
            'threshold_high': threshold_high,
            'learning_mode': learning_mode
        })

    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📂 Image Upload", "🎥 Live Detection", "📊 Analytics", "📝 History"])

    with tab1:
        image_upload_section()
    
    with tab2:
        live_detection_section()
    
    with tab3:
        analytics_section()
    
    with tab4:
        history_section()

def image_upload_section():
    """Handle image upload and processing"""
    st.markdown("### 📂 Upload Image for Defect Detection")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="upload-section">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
            help="Upload an image to detect defects"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        result = None
        if uploaded_file is not None:
            # Process uploaded image
            image = Image.open(uploaded_file)
            image_array = np.array(image)
            
            # Perform defect detection
            with st.spinner("Analyzing image for defects..."):
                result = st.session_state.detector.detect_defects(image_array)
                
                # Add to history
                st.session_state.detection_history.append(result)
            
            # Display results
            display_detection_results(image_array, result, "Uploaded Image")
    
    with col2:
        if result is not None:
            display_metrics(result)

def live_detection_section():
    """Handle live webcam detection"""
    st.markdown("### 🎥 Live Defect Detection")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Webcam feed placeholder
        webcam_placeholder = st.empty()
        
        # Control buttons
        col_start, col_stop = st.columns(2)
        with col_start:
            start_detection = st.button("▶️ Start Live Detection", type="primary")
        with col_stop:
            stop_detection = st.button("⏹️ Stop Detection")
        
        if start_detection:
            st.session_state.webcam_handler.start_detection(webcam_placeholder)
        elif stop_detection:
            st.session_state.webcam_handler.stop_detection()
    
    with col2:
        st.markdown("### 📊 Live Metrics")
        metrics_placeholder = st.empty()

def analytics_section():
    """Display analytics and charts"""
    st.markdown("### 📊 Detection Analytics")
    
    if st.session_state.detection_history:
        # Create charts
        create_analytics_charts()
    else:
        st.info("No detection data available. Upload some images or use live detection to see analytics.")

def history_section():
    """Display detection history"""
    st.markdown("### 📝 Detection History")
    
    if st.session_state.detection_history:
        # Create a simplified dataframe without complex objects
        history_data = []
        for item in st.session_state.detection_history:
            history_data.append({
                'timestamp': item.get('timestamp', ''),
                'method': item.get('method', ''),
                'defect_score': item.get('defect_score', 0),
                'status': item.get('status', ''),
                'defect_count': item.get('defect_count', 0),
                'confidence': item.get('confidence', 0)
            })
        
        history_df = pd.DataFrame(history_data)
        st.dataframe(history_df, use_container_width=True)
        
        # Export options
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📄 Generate PDF Report"):
                pdf_data = st.session_state.report_generator.generate_pdf_report(history_df)
                st.download_button(
                    label="Download PDF Report",
                    data=pdf_data,
                    file_name=f"defect_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
        
        with col2:
            csv_data = history_df.to_csv(index=False)
            st.download_button(
                label="📊 Download CSV Data",
                data=csv_data,
                file_name=f"defect_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    else:
        st.info("No detection history available yet.")

def display_detection_results(original_image, result, title):
    """Display detection results with visual feedback"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### {title}")
        st.image(original_image, caption="Original Image", use_container_width=True)
    
    with col2:
        st.markdown("#### Processed Image")
        if result['processed_image'] is not None:
            st.image(result['processed_image'], caption="Defects Highlighted", use_container_width=True)
        
        # Detection explanation
        if st.session_state.detector.settings.get('learning_mode', False):
            st.markdown("#### 🧠 Detection Process")
            for step in result.get('detection_steps', []):
                st.markdown(f"**{step['step']}:** {step['description']}")

def display_metrics(result):
    """Display detection metrics"""
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("Defect Score", f"{result['defect_score']:.1f}%")
    st.metric("Status", result['status'])
    st.metric("Defect Count", result['defect_count'])
    st.metric("Confidence", f"{result['confidence']:.1f}%")
    st.markdown('</div>', unsafe_allow_html=True)

def create_analytics_charts():
    """Create analytics charts"""
    history_df = pd.DataFrame(st.session_state.detection_history)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Defect score distribution
        fig1 = px.histogram(
            history_df, 
            x='defect_score', 
            title="Defect Score Distribution",
            color_discrete_sequence=['#667eea']
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Status pie chart
        status_counts = history_df['status'].value_counts()
        fig2 = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Detection Status Distribution",
            color_discrete_sequence=['#764ba2', '#667eea']
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Time series of defect scores
    if len(history_df) > 1:
        fig3 = px.line(
            history_df, 
            x='timestamp', 
            y='defect_score',
            title="Defect Score Over Time",
            color_discrete_sequence=['#667eea']
        )
        st.plotly_chart(fig3, use_container_width=True)

if __name__ == "__main__":
    main()
