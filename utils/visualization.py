"""
Visual Feedback and Visualization Utilities
Handles image processing, overlays, and visual enhancements
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from typing import Dict, List, Tuple, Any
import streamlit as st

class VisualFeedback:
    """
    Class for creating visual feedback and overlays for defect detection
    """
    
    def __init__(self):
        self.colors = {
            'defect': (0, 255, 0),      # Green
            'severe': (0, 0, 255),      # Red
            'moderate': (0, 165, 255),  # Orange
            'minor': (255, 255, 0),     # Cyan
            'info': (255, 0, 255)       # Magenta
        }
    
    def create_heatmap_overlay(self, image: np.ndarray, defect_regions: List, 
                              intensity_map: np.ndarray = None) -> np.ndarray:
        """
        Create a heatmap overlay showing defect intensity
        """
        result = image.copy()
        
        if intensity_map is not None:
            # Normalize intensity map
            intensity_map = cv2.normalize(intensity_map, None, 0, 255, cv2.NORM_MINMAX)
            
            # Create heatmap
            heatmap = cv2.applyColorMap(intensity_map.astype(np.uint8), cv2.COLORMAP_JET)
            
            # Blend with original image
            result = cv2.addWeighted(result, 0.7, heatmap, 0.3, 0)
        
        return result
    
    def draw_bounding_boxes(self, image: np.ndarray, defects: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes around detected defects
        """
        result = image.copy()
        
        for i, defect in enumerate(defects):
            # Get bounding box coordinates
            x, y, w, h = defect.get('bbox', (0, 0, 0, 0))
            
            # Determine color based on severity
            severity = defect.get('severity', 'minor')
            color = self._get_severity_color(severity)
            
            # Draw bounding box
            cv2.rectangle(result, (x, y), (x + w, y + h), color, 2)
            
            # Add label
            label = f"Defect {i+1}: {severity}"
            cv2.putText(result, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, color, 2)
        
        return result
    
    def create_comparison_view(self, original: np.ndarray, processed: np.ndarray) -> np.ndarray:
        """
        Create side-by-side comparison view
        """
        # Ensure both images have the same height
        h1, w1 = original.shape[:2]
        h2, w2 = processed.shape[:2]
        
        if h1 != h2:
            # Resize to match the smaller height
            target_height = min(h1, h2)
            original = cv2.resize(original, (int(w1 * target_height / h1), target_height))
            processed = cv2.resize(processed, (int(w2 * target_height / h2), target_height))
        
        # Create side-by-side view
        comparison = np.hstack([original, processed])
        
        # Add separator line
        h, w = comparison.shape[:2]
        cv2.line(comparison, (w//2, 0), (w//2, h), (255, 255, 255), 2)
        
        # Add labels
        cv2.putText(comparison, "Original", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                   1, (255, 255, 255), 2)
        cv2.putText(comparison, "Processed", (w//2 + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                   1, (255, 255, 255), 2)
        
        return comparison
    
    def create_confidence_visualization(self, image: np.ndarray, confidence_map: np.ndarray) -> np.ndarray:
        """
        Create visualization showing detection confidence
        """
        result = image.copy()
        
        # Normalize confidence map
        confidence_map = cv2.normalize(confidence_map, None, 0, 255, cv2.NORM_MINMAX)
        
        # Create confidence overlay
        confidence_overlay = np.zeros_like(image)
        confidence_overlay[:, :, 0] = confidence_map  # Red channel for confidence
        
        # Blend with original
        result = cv2.addWeighted(result, 0.8, confidence_overlay, 0.2, 0)
        
        return result
    
    def create_step_by_step_visualization(self, image: np.ndarray, steps: List[Dict]) -> List[np.ndarray]:
        """
        Create step-by-step visualization for learning mode
        """
        visualizations = []
        current_image = image.copy()
        
        for step in steps:
            step_name = step.get('step', 'Unknown Step')
            description = step.get('description', '')
            
            # Create visualization for this step
            step_image = current_image.copy()
            
            # Add step information
            cv2.putText(step_image, step_name, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.8, (255, 255, 255), 2)
            cv2.putText(step_image, description, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (200, 200, 200), 1)
            
            visualizations.append(step_image)
        
        return visualizations
    
    def create_metrics_dashboard(self, metrics: Dict[str, Any]) -> go.Figure:
        """
        Create an interactive metrics dashboard
        """
        # Create subplots
        fig = go.Figure()
        
        # Add gauge for defect score
        fig.add_trace(go.Indicator(
            mode = "gauge+number+delta",
            value = metrics.get('defect_score', 0),
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Defect Score (%)"},
            delta = {'reference': 5},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 5], 'color': "lightgray"},
                    {'range': [5, 20], 'color': "yellow"},
                    {'range': [20, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 10
                }
            }
        ))
        
        fig.update_layout(
            title="Defect Detection Metrics",
            font={'color': "darkblue", 'family': "Arial"}
        )
        
        return fig
    
    def create_defect_statistics_chart(self, history_data: List[Dict]) -> go.Figure:
        """
        Create statistics chart from detection history
        """
        if not history_data:
            return go.Figure()
        
        # Extract data
        timestamps = [item.get('timestamp', '') for item in history_data]
        scores = [item.get('defect_score', 0) for item in history_data]
        statuses = [item.get('status', 'Unknown') for item in history_data]
        
        # Create line chart for defect scores over time
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=scores,
            mode='lines+markers',
            name='Defect Score',
            line=dict(color='#667eea', width=3),
            marker=dict(size=8)
        ))
        
        # Add threshold line
        fig.add_hline(y=5, line_dash="dash", line_color="red", 
                     annotation_text="Defect Threshold")
        
        fig.update_layout(
            title="Defect Score Trend Over Time",
            xaxis_title="Time",
            yaxis_title="Defect Score (%)",
            hovermode='x unified',
            template="plotly_white"
        )
        
        return fig
    
    def create_severity_distribution_chart(self, history_data: List[Dict]) -> go.Figure:
        """
        Create pie chart showing severity distribution
        """
        if not history_data:
            return go.Figure()
        
        # Count severities
        severity_counts = {}
        for item in history_data:
            score = item.get('defect_score', 0)
            if score < 2:
                severity = 'Minor'
            elif score < 10:
                severity = 'Moderate'
            else:
                severity = 'Severe'
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Create pie chart
        fig = go.Figure(data=[go.Pie(
            labels=list(severity_counts.keys()),
            values=list(severity_counts.values()),
            hole=0.3,
            marker_colors=['#90EE90', '#FFA500', '#FF6B6B']
        )])
        
        fig.update_layout(
            title="Defect Severity Distribution",
            annotations=[dict(text='Severity', x=0.5, y=0.5, font_size=20, showarrow=False)]
        )
        
        return fig
    
    def _get_severity_color(self, severity: str) -> Tuple[int, int, int]:
        """
        Get color based on defect severity
        """
        color_map = {
            'minor': self.colors['minor'],
            'moderate': self.colors['moderate'],
            'severe': self.colors['severe'],
            'critical': self.colors['severe']
        }
        return color_map.get(severity.lower(), self.colors['defect'])
    
    def create_animated_gif(self, images: List[np.ndarray], output_path: str, 
                           duration: int = 500) -> str:
        """
        Create animated GIF from sequence of images
        """
        try:
            from PIL import Image as PILImage
            
            # Convert numpy arrays to PIL Images
            pil_images = []
            for img in images:
                if len(img.shape) == 3:
                    pil_img = PILImage.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                else:
                    pil_img = PILImage.fromarray(img)
                pil_images.append(pil_img)
            
            # Save as animated GIF
            pil_images[0].save(
                output_path,
                save_all=True,
                append_images=pil_images[1:],
                duration=duration,
                loop=0
            )
            
            return output_path
        except ImportError:
            st.warning("PIL not available for GIF creation")
            return None
    
    def enhance_image_contrast(self, image: np.ndarray, alpha: float = 1.2, 
                             beta: int = 30) -> np.ndarray:
        """
        Enhance image contrast for better defect visibility
        """
        enhanced = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)
        return enhanced
    
    def apply_noise_reduction(self, image: np.ndarray, method: str = 'bilateral') -> np.ndarray:
        """
        Apply noise reduction to improve detection accuracy
        """
        if method == 'bilateral':
            return cv2.bilateralFilter(image, 9, 75, 75)
        elif method == 'gaussian':
            return cv2.GaussianBlur(image, (5, 5), 0)
        elif method == 'median':
            return cv2.medianBlur(image, 5)
        else:
            return image
