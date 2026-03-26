#!/usr/bin/env python3
"""
Captcha Analyzer - Image Processing & Distance Calculation
Advanced computer vision techniques for captcha analysis
"""

import cv2
import numpy as np
from PIL import Image
import os

from utils import log_action


class CaptchaAnalyzer:
    """
    Analyzes captcha images to determine slider distance
    """
    
    def __init__(self):
        """Initialize the analyzer"""
        self.debug_mode = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
    
    def load_image(self, image_path):
        """
        Load image from file path
        
        Args:
            image_path: Path to image file
            
        Returns:
            numpy.ndarray: Loaded image or None
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                log_action(f"Failed to load image: {image_path}", "ERROR")
            return img
        except Exception as e:
            log_action(f"Error loading image {image_path}: {e}", "ERROR")
            return None
    
    def preprocess_image(self, img):
        """
        Preprocess image for better edge detection
        
        Args:
            img: Input image
            
        Returns:
            numpy.ndarray: Preprocessed image
        """
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        return thresh
    
    def detect_edges(self, img):
        """
        Detect edges in image using Canny edge detection
        
        Args:
            img: Input image
            
        Returns:
            numpy.ndarray: Edge-detected image
        """
        # Canny edge detection
        edges = cv2.Canny(img, 50, 150)
        
        # Dilate edges to make them more prominent
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=1)
        
        return dilated
    
    def template_matching(self, background, piece):
        """
        Use template matching to find piece position in background
        
        Args:
            background: Background image
            piece: Piece/slider image
            
        Returns:
            int: X-coordinate of match or None
        """
        try:
            # Convert to grayscale
            bg_gray = cv2.cvtColor(background, cv2.COLOR_BGR2GRAY)
            piece_gray = cv2.cvtColor(piece, cv2.COLOR_BGR2GRAY)
            
            # Perform template matching
            result = cv2.matchTemplate(bg_gray, piece_gray, cv2.TM_CCOEFF_NORMED)
            
            # Get the best match position
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if self.debug_mode:
                log_action(f"Template matching confidence: {max_val:.4f}")
            
            # Return x-coordinate of match
            return max_loc[0] if max_val > 0.5 else None
            
        except Exception as e:
            log_action(f"Template matching error: {e}", "ERROR")
            return None
    
    def find_gap_by_contours(self, background):
        """
        Find gap position by analyzing contours
        
        Args:
            background: Background image
            
        Returns:
            int: X-coordinate of gap or None
        """
        try:
            # Preprocess image
            processed = self.preprocess_image(background)
            
            # Detect edges
            edges = self.detect_edges(processed)
            
            # Find contours
            contours, _ = cv2.findContours(
                edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            # Filter contours by area (gap is typically a distinct shape)
            gap_contours = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if 1000 < area < 10000:  # Adjust based on captcha size
                    gap_contours.append(contour)
            
            if not gap_contours:
                return None
            
            # Get the leftmost contour (likely the gap)
            leftmost_contour = min(gap_contours, key=lambda c: cv2.boundingRect(c)[0])
            x, y, w, h = cv2.boundingRect(leftmost_contour)
            
            if self.debug_mode:
                log_action(f"Gap found at x={x}, width={w}")
            
            return x
            
        except Exception as e:
            log_action(f"Contour detection error: {e}", "ERROR")
            return None
    
    def find_gap_by_edge_density(self, background):
        """
        Find gap by analyzing edge density along horizontal axis
        
        Args:
            background: Background image
            
        Returns:
            int: X-coordinate of gap or None
        """
        try:
            # Preprocess and detect edges
            processed = self.preprocess_image(background)
            edges = self.detect_edges(processed)
            
            # Calculate vertical edge density for each column
            height, width = edges.shape
            edge_density = np.sum(edges, axis=0) / height
            
            # Find columns with low edge density (potential gap area)
            threshold = np.mean(edge_density) * 0.5
            low_density_indices = np.where(edge_density < threshold)[0]
            
            if len(low_density_indices) == 0:
                return None
            
            # Find continuous regions of low density
            gaps = []
            start = low_density_indices[0]
            for i in range(1, len(low_density_indices)):
                if low_density_indices[i] != low_density_indices[i-1] + 1:
                    gaps.append((start, low_density_indices[i-1]))
                    start = low_density_indices[i]
            gaps.append((start, low_density_indices[-1]))
            
            # Find the most significant gap (largest width)
            significant_gaps = [(s, e) for s, e in gaps if e - s > 20]
            if not significant_gaps:
                return None
            
            gap_start, gap_end = max(significant_gaps, key=lambda g: g[1] - g[0])
            gap_center = (gap_start + gap_end) // 2
            
            if self.debug_mode:
                log_action(f"Edge density gap found at x={gap_center}")
            
            return gap_center
            
        except Exception as e:
            log_action(f"Edge density analysis error: {e}", "ERROR")
            return None
    
    def find_gap_position(self, bg_path, piece_path):
        """
        Main method to find gap position using multiple techniques
        
        Args:
            bg_path: Path to background image
            piece_path: Path to piece image
            
        Returns:
            int: Distance to slide in pixels or None
        """
        # Load images
        background = self.load_image(bg_path)
        piece = self.load_image(piece_path)
        
        if background is None or piece is None:
            log_action("Failed to load images for analysis", "ERROR")
            return None
        
        log_action("Analyzing captcha images...")
        
        # Try multiple detection methods
        results = []
        
        # Method 1: Template Matching
        tm_result = self.template_matching(background, piece)
        if tm_result:
            results.append(tm_result)
            log_action(f"Template matching result: {tm_result}px")
        
        # Method 2: Contour Detection
        contour_result = self.find_gap_by_contours(background)
        if contour_result:
            results.append(contour_result)
            log_action(f"Contour detection result: {contour_result}px")
        
        # Method 3: Edge Density Analysis
        edge_result = self.find_gap_by_edge_density(background)
        if edge_result:
            results.append(edge_result)
            log_action(f"Edge density result: {edge_result}px")
        
        if not results:
            log_action("All detection methods failed", "ERROR")
            return None
        
        # Return the median of all successful results for robustness
        final_distance = int(np.median(results))
        log_action(f"Final calculated distance: {final_distance}px", "INFO")
        
        return final_distance
    
    def save_debug_image(self, img, filename):
        """
        Save debug image for troubleshooting
        
        Args:
            img: Image to save
            filename: Output filename
        """
        if self.debug_mode:
            try:
                debug_dir = 'debug_images'
                os.makedirs(debug_dir, exist_ok=True)
                output_path = os.path.join(debug_dir, filename)
                cv2.imwrite(output_path, img)
                log_action(f"Debug image saved: {output_path}")
            except Exception as e:
                log_action(f"Failed to save debug image: {e}", "WARNING")


if __name__ == "__main__":
    # Test the analyzer
    analyzer = CaptchaAnalyzer()
    
    # Example usage
    bg_path = 'background.png'
    piece_path = 'piece.png'
    
    if os.path.exists(bg_path) and os.path.exists(piece_path):
        distance = analyzer.find_gap_position(bg_path, piece_path)
        if distance:
            print(f"✓ Gap detected at: {distance}px")
        else:
            print("✗ Failed to detect gap")
    else:
        print("Test images not found. Please provide background.png and piece.png")
