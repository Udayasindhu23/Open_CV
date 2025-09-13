"""
Core Defect Detection Algorithms
Implements various computer vision techniques for defect detection
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Any
import logging

class DefectDetector:
    """
    Main class for defect detection using various computer vision techniques
    """
    
    def __init__(self):
        self.settings = {
            'method': 'Combined Approach',
            'sensitivity': 0.5,
            'threshold_low': 100,
            'threshold_high': 200,
            'learning_mode': False
        }
        self.detection_steps = []
        
    def update_settings(self, new_settings: Dict[str, Any]):
        """Update detection settings"""
        self.settings.update(new_settings)
    
    def detect_defects(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Main defect detection function
        Returns comprehensive detection results
        """
        self.detection_steps = []
        
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()
        
        method = self.settings['method']
        
        if method == "Canny Edge Detection":
            result = self._canny_detection(gray, image)
        elif method == "Contour Analysis":
            result = self._contour_detection(gray, image)
        elif method == "Color-based Detection":
            result = self._color_detection(image)
        elif method == "Blob Detection":
            result = self._blob_detection(gray, image)
        else:  # Combined Approach
            result = self._combined_detection(gray, image)
        
        # Add metadata
        result['timestamp'] = np.datetime64('now')
        result['method'] = method
        result['settings'] = self.settings.copy()
        
        return result
    
    def _canny_detection(self, gray: np.ndarray, original: np.ndarray) -> Dict[str, Any]:
        """Canny edge detection for defect identification"""
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '1. Preprocessing',
                'description': 'Converting image to grayscale and applying Gaussian blur'
            })
        
        # Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '2. Edge Detection',
                'description': f'Applying Canny edge detection with thresholds {self.settings["threshold_low"]}-{self.settings["threshold_high"]}'
            })
        
        # Canny edge detection
        edges = cv2.Canny(blurred, self.settings['threshold_low'], self.settings['threshold_high'])
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '3. Morphological Operations',
                'description': 'Applying morphological closing to connect broken edges'
            })
        
        # Morphological operations to connect broken edges
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by area
        min_area = int(gray.shape[0] * gray.shape[1] * 0.001 * self.settings['sensitivity'])
        defect_contours = [c for c in contours if cv2.contourArea(c) > min_area]
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '4. Contour Analysis',
                'description': f'Found {len(defect_contours)} potential defect regions after filtering by area'
            })
        
        # Create visualization
        result_image = original.copy()
        cv2.drawContours(result_image, defect_contours, -1, (0, 255, 0), 2)
        
        # Calculate defect score
        total_area = gray.shape[0] * gray.shape[1]
        defect_area = sum(cv2.contourArea(c) for c in defect_contours)
        defect_score = (defect_area / total_area) * 100
        
        return {
            'processed_image': result_image,
            'defect_score': defect_score,
            'defect_count': len(defect_contours),
            'status': 'Defective' if defect_score > 5 else 'Non-Defective',
            'confidence': min(95, defect_score * 2),
            'detection_steps': self.detection_steps,
            'contours': defect_contours
        }
    
    def _contour_detection(self, gray: np.ndarray, original: np.ndarray) -> Dict[str, Any]:
        """Contour-based defect detection"""
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '1. Thresholding',
                'description': 'Applying adaptive thresholding to create binary image'
            })
        
        # Adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '2. Morphological Operations',
                'description': 'Applying opening and closing operations to clean the binary image'
            })
        
        # Morphological operations
        kernel = np.ones((3, 3), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Analyze contours for defects
        defect_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            
            if perimeter > 0:
                circularity = 4 * np.pi * area / (perimeter * perimeter)
                # Defects often have irregular shapes (low circularity)
                if area > 100 and circularity < 0.7:
                    defect_contours.append(contour)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '3. Shape Analysis',
                'description': f'Analyzed {len(contours)} contours, found {len(defect_contours)} irregular shapes indicating defects'
            })
        
        # Create visualization
        result_image = original.copy()
        cv2.drawContours(result_image, defect_contours, -1, (0, 0, 255), 2)
        
        # Calculate metrics
        total_area = gray.shape[0] * gray.shape[1]
        defect_area = sum(cv2.contourArea(c) for c in defect_contours)
        defect_score = (defect_area / total_area) * 100
        
        return {
            'processed_image': result_image,
            'defect_score': defect_score,
            'defect_count': len(defect_contours),
            'status': 'Defective' if defect_score > 3 else 'Non-Defective',
            'confidence': min(95, defect_score * 3),
            'detection_steps': self.detection_steps,
            'contours': defect_contours
        }
    
    def _color_detection(self, image: np.ndarray) -> Dict[str, Any]:
        """Color-based defect detection"""
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '1. Color Space Conversion',
                'description': 'Converting to HSV color space for better color analysis'
            })
        
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '2. Color Range Detection',
                'description': 'Detecting color variations that may indicate defects'
            })
        
        # Define color ranges for common defects (dark spots, discoloration)
        # Dark defects
        lower_dark = np.array([0, 0, 0])
        upper_dark = np.array([180, 255, 50])
        mask_dark = cv2.inRange(hsv, lower_dark, upper_dark)
        
        # Bright defects
        lower_bright = np.array([0, 0, 200])
        upper_bright = np.array([180, 30, 255])
        mask_bright = cv2.inRange(hsv, lower_bright, upper_bright)
        
        # Combine masks
        defect_mask = cv2.bitwise_or(mask_dark, mask_bright)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '3. Morphological Filtering',
                'description': 'Removing noise and connecting defect regions'
            })
        
        # Morphological operations
        kernel = np.ones((5, 5), np.uint8)
        defect_mask = cv2.morphologyEx(defect_mask, cv2.MORPH_OPEN, kernel)
        defect_mask = cv2.morphologyEx(defect_mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(defect_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter by area
        min_area = int(image.shape[0] * image.shape[1] * 0.0005 * self.settings['sensitivity'])
        defect_contours = [c for c in contours if cv2.contourArea(c) > min_area]
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '4. Defect Classification',
                'description': f'Found {len(defect_contours)} color-based defects after area filtering'
            })
        
        # Create visualization
        result_image = image.copy()
        cv2.drawContours(result_image, defect_contours, -1, (255, 0, 0), 2)
        
        # Calculate metrics
        total_area = image.shape[0] * image.shape[1]
        defect_area = sum(cv2.contourArea(c) for c in defect_contours)
        defect_score = (defect_area / total_area) * 100
        
        return {
            'processed_image': result_image,
            'defect_score': defect_score,
            'defect_count': len(defect_contours),
            'status': 'Defective' if defect_score > 2 else 'Non-Defective',
            'confidence': min(95, defect_score * 4),
            'detection_steps': self.detection_steps,
            'contours': defect_contours
        }
    
    def _blob_detection(self, gray: np.ndarray, original: np.ndarray) -> Dict[str, Any]:
        """Blob detection for defect identification"""
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '1. Blob Detector Setup',
                'description': 'Configuring SimpleBlobDetector parameters for defect detection'
            })
        
        # Setup SimpleBlobDetector parameters
        params = cv2.SimpleBlobDetector_Params()
        
        # Filter by area
        params.filterByArea = True
        params.minArea = int(gray.shape[0] * gray.shape[1] * 0.0001 * self.settings['sensitivity'])
        params.maxArea = int(gray.shape[0] * gray.shape[1] * 0.1)
        
        # Filter by circularity
        params.filterByCircularity = True
        params.minCircularity = 0.1
        
        # Filter by convexity
        params.filterByConvexity = True
        params.minConvexity = 0.5
        
        # Filter by inertia
        params.filterByInertia = True
        params.minInertiaRatio = 0.1
        
        # Create detector
        detector = cv2.SimpleBlobDetector_create(params)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '2. Blob Detection',
                'description': 'Detecting blobs that match defect characteristics'
            })
        
        # Detect blobs
        keypoints = detector.detect(gray)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '3. Keypoint Analysis',
                'description': f'Found {len(keypoints)} potential defect blobs'
            })
        
        # Create visualization
        result_image = cv2.drawKeypoints(original, keypoints, np.array([]), (0, 0, 255),
                                       cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
        
        # Calculate metrics
        total_area = gray.shape[0] * gray.shape[1]
        blob_area = sum(kp.size * kp.size * np.pi for kp in keypoints)
        defect_score = (blob_area / total_area) * 100
        
        return {
            'processed_image': result_image,
            'defect_score': defect_score,
            'defect_count': len(keypoints),
            'status': 'Defective' if defect_score > 1 else 'Non-Defective',
            'confidence': min(95, defect_score * 5),
            'detection_steps': self.detection_steps,
            'keypoints': keypoints
        }
    
    def _combined_detection(self, gray: np.ndarray, original: np.ndarray) -> Dict[str, Any]:
        """Combined approach using multiple detection methods"""
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '1. Multi-Method Analysis',
                'description': 'Running multiple detection algorithms for comprehensive analysis'
            })
        
        # Run different detection methods
        canny_result = self._canny_detection(gray, original)
        contour_result = self._contour_detection(gray, original)
        color_result = self._color_detection(original)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '2. Result Fusion',
                'description': 'Combining results from multiple detection methods'
            })
        
        # Combine results (weighted average)
        weights = {'canny': 0.4, 'contour': 0.3, 'color': 0.3}
        combined_score = (
            canny_result['defect_score'] * weights['canny'] +
            contour_result['defect_score'] * weights['contour'] +
            color_result['defect_score'] * weights['color']
        )
        
        combined_count = max(
            canny_result['defect_count'],
            contour_result['defect_count'],
            color_result['defect_count']
        )
        
        # Create combined visualization
        result_image = original.copy()
        
        # Draw all detected defects
        if 'contours' in canny_result:
            cv2.drawContours(result_image, canny_result['contours'], -1, (0, 255, 0), 2)
        if 'contours' in contour_result:
            cv2.drawContours(result_image, contour_result['contours'], -1, (0, 0, 255), 2)
        if 'contours' in color_result:
            cv2.drawContours(result_image, color_result['contours'], -1, (255, 0, 0), 2)
        
        if self.settings['learning_mode']:
            self.detection_steps.append({
                'step': '3. Final Assessment',
                'description': f'Combined analysis shows {combined_score:.1f}% defect score with {combined_count} defect regions'
            })
        
        return {
            'processed_image': result_image,
            'defect_score': combined_score,
            'defect_count': combined_count,
            'status': 'Defective' if combined_score > 3 else 'Non-Defective',
            'confidence': min(95, combined_score * 2.5),
            'detection_steps': self.detection_steps,
            'individual_results': {
                'canny': canny_result,
                'contour': contour_result,
                'color': color_result
            }
        }
