"""
Webcam and Live Feed Handling
Manages real-time video capture and processing
"""

import cv2
import numpy as np
import streamlit as st
import threading
import time
from typing import Optional, Callable
import queue

class WebcamHandler:
    """
    Handles webcam capture and real-time defect detection
    """
    
    def __init__(self):
        self.cap = None
        self.is_running = False
        self.frame_queue = queue.Queue(maxsize=10)
        self.detection_thread = None
        self.capture_thread = None
        self.latest_result = None
        self.frame_count = 0
        
    def start_detection(self, placeholder, detector=None):
        """
        Start live detection with webcam feed
        """
        if self.is_running:
            return
        
        try:
            # Initialize webcam
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                st.error("Could not open webcam. Please check if camera is connected.")
                return
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_running = True
            
            # Start capture thread
            self.capture_thread = threading.Thread(target=self._capture_frames)
            self.capture_thread.daemon = True
            self.capture_thread.start()
            
            # Start detection thread
            self.detection_thread = threading.Thread(
                target=self._process_frames, 
                args=(placeholder, detector)
            )
            self.detection_thread.daemon = True
            self.detection_thread.start()
            
            st.success("Live detection started!")
            
        except Exception as e:
            st.error(f"Error starting webcam: {str(e)}")
            self.stop_detection()
    
    def stop_detection(self):
        """
        Stop live detection
        """
        self.is_running = False
        
        if self.cap:
            self.cap.release()
        
        # Wait for threads to finish
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=1)
        
        if self.detection_thread and self.detection_thread.is_alive():
            self.detection_thread.join(timeout=1)
        
        # Clear queue
        while not self.frame_queue.empty():
            try:
                self.frame_queue.get_nowait()
            except queue.Empty:
                break
        
        st.info("Live detection stopped.")
    
    def _capture_frames(self):
        """
        Capture frames from webcam in separate thread
        """
        while self.is_running and self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Add to queue (non-blocking)
                try:
                    self.frame_queue.put_nowait(frame_rgb)
                except queue.Full:
                    # Remove oldest frame if queue is full
                    try:
                        self.frame_queue.get_nowait()
                        self.frame_queue.put_nowait(frame_rgb)
                    except queue.Empty:
                        pass
            else:
                time.sleep(0.01)
    
    def _process_frames(self, placeholder, detector):
        """
        Process frames for defect detection in separate thread
        """
        while self.is_running:
            try:
                # Get frame from queue
                frame = self.frame_queue.get(timeout=1)
                
                if detector:
                    # Perform defect detection
                    result = detector.detect_defects(frame)
                    self.latest_result = result
                    
                    # Create visualization
                    display_frame = self._create_display_frame(frame, result)
                else:
                    display_frame = frame
                
                # Update display
                placeholder.image(display_frame, caption="Live Feed", use_column_width=True)
                
                self.frame_count += 1
                
            except queue.Empty:
                continue
            except Exception as e:
                st.error(f"Error processing frame: {str(e)}")
                break
    
    def _create_display_frame(self, original_frame, detection_result):
        """
        Create display frame with detection results
        """
        # Get processed image
        processed = detection_result.get('processed_image', original_frame)
        
        # Create side-by-side view
        display_frame = self._create_comparison_view(original_frame, processed)
        
        # Add detection info overlay
        display_frame = self._add_info_overlay(display_frame, detection_result)
        
        return display_frame
    
    def _create_comparison_view(self, original, processed):
        """
        Create side-by-side comparison view
        """
        # Resize images to same height
        h1, w1 = original.shape[:2]
        h2, w2 = processed.shape[:2]
        
        target_height = min(h1, h2, 240)  # Limit height for performance
        
        if h1 != target_height:
            original = cv2.resize(original, (int(w1 * target_height / h1), target_height))
        if h2 != target_height:
            processed = cv2.resize(processed, (int(w2 * target_height / h2), target_height))
        
        # Create side-by-side view
        comparison = np.hstack([original, processed])
        
        # Add separator
        h, w = comparison.shape[:2]
        cv2.line(comparison, (w//2, 0), (w//2, h), (255, 255, 255), 2)
        
        return comparison
    
    def _add_info_overlay(self, frame, result):
        """
        Add detection information overlay
        """
        # Create overlay
        overlay = frame.copy()
        
        # Add semi-transparent background
        cv2.rectangle(overlay, (10, 10), (300, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Add text information
        y_offset = 30
        line_height = 20
        
        info_texts = [
            f"Defect Score: {result.get('defect_score', 0):.1f}%",
            f"Status: {result.get('status', 'Unknown')}",
            f"Defect Count: {result.get('defect_count', 0)}",
            f"Confidence: {result.get('confidence', 0):.1f}%",
            f"Frame: {self.frame_count}"
        ]
        
        for text in info_texts:
            cv2.putText(frame, text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (255, 255, 255), 1)
            y_offset += line_height
        
        return frame
    
    def get_latest_result(self):
        """
        Get the latest detection result
        """
        return self.latest_result
    
    def get_frame_count(self):
        """
        Get current frame count
        """
        return self.frame_count
    
    def is_active(self):
        """
        Check if webcam is currently active
        """
        return self.is_running and self.cap is not None
    
    def get_camera_info(self):
        """
        Get camera information
        """
        if not self.cap:
            return None
        
        info = {
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': self.cap.get(cv2.CAP_PROP_FPS),
            'brightness': self.cap.get(cv2.CAP_PROP_BRIGHTNESS),
            'contrast': self.cap.get(cv2.CAP_PROP_CONTRAST),
            'saturation': self.cap.get(cv2.CAP_PROP_SATURATION)
        }
        
        return info
    
    def adjust_camera_settings(self, brightness=None, contrast=None, saturation=None):
        """
        Adjust camera settings
        """
        if not self.cap:
            return False
        
        try:
            if brightness is not None:
                self.cap.set(cv2.CAP_PROP_BRIGHTNESS, brightness)
            if contrast is not None:
                self.cap.set(cv2.CAP_PROP_CONTRAST, contrast)
            if saturation is not None:
                self.cap.set(cv2.CAP_PROP_SATURATION, saturation)
            
            return True
        except Exception as e:
            st.error(f"Error adjusting camera settings: {str(e)}")
            return False
    
    def capture_snapshot(self):
        """
        Capture a snapshot from the current frame
        """
        if not self.is_running or self.frame_queue.empty():
            return None
        
        try:
            # Get latest frame
            frame = self.frame_queue.get_nowait()
            return frame
        except queue.Empty:
            return None
    
    def __del__(self):
        """
        Cleanup when object is destroyed
        """
        self.stop_detection()
