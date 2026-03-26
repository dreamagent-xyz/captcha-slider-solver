#!/usr/bin/env python3
"""
Captcha Slider Solver - Main Automation Script
Automatically solves slider-based captchas with human-like movements
"""

import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from captcha_analyzer import CaptchaAnalyzer
from config import CaptchaConfig
from utils import setup_driver, save_screenshot, log_action


class CaptchaSolver:
    """
    Main class for solving slider captchas with advanced automation
    """
    
    def __init__(self, driver=None, config=None):
        """
        Initialize the solver
        
        Args:
            driver: Selenium WebDriver instance (optional)
            config: CaptchaConfig instance (optional)
        """
        self.driver = driver or setup_driver()
        self.config = config or CaptchaConfig()
        self.analyzer = CaptchaAnalyzer()
        self.wait = WebDriverWait(self.driver, self.config.WAIT_TIMEOUT)
        
    def wait_for_captcha(self):
        """
        Wait for captcha element to appear
        
        Returns:
            bool: True if captcha found, False otherwise
        """
        try:
            log_action("Waiting for captcha to load...")
            self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.config.SLIDER_SELECTOR))
            )
            time.sleep(random.uniform(0.5, 1.0))  # Human-like delay
            return True
        except TimeoutException:
            log_action("Captcha not found within timeout period", "WARNING")
            return False
    
    def extract_captcha_images(self):
        """
        Extract background and slider piece images
        
        Returns:
            tuple: (background_image_path, piece_image_path) or (None, None)
        """
        try:
            log_action("Extracting captcha images...")
            
            # Get background image
            bg_element = self.driver.find_element(By.CSS_SELECTOR, self.config.BACKGROUND_SELECTOR)
            bg_src = bg_element.get_attribute('src')
            
            # Get slider piece image
            piece_element = self.driver.find_element(By.CSS_SELECTOR, self.config.PIECE_SELECTOR)
            piece_src = piece_element.get_attribute('src')
            
            # Determine if images are Base64 or URLs
            from utils import is_base64, download_image, save_base64_image
            
            if is_base64(bg_src):
                bg_path = save_base64_image(bg_src, 'background.png')
            else:
                bg_path = download_image(bg_src, 'background.png')
            
            if is_base64(piece_src):
                piece_path = save_base64_image(piece_src, 'piece.png')
            else:
                piece_path = download_image(piece_src, 'piece.png')
            
            log_action(f"Images extracted: {bg_path}, {piece_path}", "SUCCESS")
            return bg_path, piece_path
            
        except NoSuchElementException as e:
            log_action(f"Failed to find image elements: {e}", "ERROR")
            return None, None
        except Exception as e:
            log_action(f"Error extracting images: {e}", "ERROR")
            return None, None
    
    def calculate_slide_distance(self, bg_path, piece_path):
        """
        Calculate the distance to slide
        
        Args:
            bg_path: Path to background image
            piece_path: Path to piece image
            
        Returns:
            int: Distance in pixels, or None if calculation fails
        """
        try:
            log_action("Calculating slide distance...")
            distance = self.analyzer.find_gap_position(bg_path, piece_path)
            
            if distance:
                # Apply scaling factor if configured
                adjusted_distance = int(distance * self.config.DISTANCE_SCALE_FACTOR)
                log_action(f"Calculated distance: {adjusted_distance}px", "SUCCESS")
                return adjusted_distance
            else:
                log_action("Failed to calculate distance", "ERROR")
                return None
                
        except Exception as e:
            log_action(f"Error calculating distance: {e}", "ERROR")
            return None
    
    def generate_human_trajectory(self, distance):
        """
        Generate human-like mouse movement trajectory
        
        Args:
            distance: Total distance to move
            
        Returns:
            list: List of (offset, pause) tuples
        """
        trajectory = []
        current = 0
        
        # Acceleration phase (30%)
        accel_distance = distance * 0.3
        while current < accel_distance:
            move = random.uniform(2, 5)
            current += move
            trajectory.append((move, random.uniform(0.005, 0.015)))
        
        # Constant speed phase (50%)
        constant_distance = distance * 0.5
        target = current + constant_distance
        while current < target:
            move = random.uniform(4, 8)
            current += move
            trajectory.append((move, random.uniform(0.01, 0.02)))
        
        # Deceleration phase (20%)
        remaining = distance - current
        while remaining > 1:
            move = min(random.uniform(1, 3), remaining)
            current += move
            remaining = distance - current
            trajectory.append((move, random.uniform(0.015, 0.03)))
        
        # Final adjustment
        if remaining > 0:
            trajectory.append((remaining, random.uniform(0.02, 0.05)))
        
        return trajectory
    
    def perform_slide(self, distance):
        """
        Perform the slider movement with human-like behavior
        
        Args:
            distance: Distance to slide in pixels
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            log_action(f"Performing slide movement: {distance}px...")
            
            slider = self.driver.find_element(By.CSS_SELECTOR, self.config.SLIDER_SELECTOR)
            
            # Get slider's initial position
            initial_x = slider.location['x']
            
            # Create action chain
            action = ActionChains(self.driver)
            
            # Click and hold
            action.click_and_hold(slider).perform()
            time.sleep(random.uniform(0.1, 0.2))
            
            # Generate human-like trajectory
            trajectory = self.generate_human_trajectory(distance)
            
            # Move along trajectory
            for offset, pause in trajectory:
                action.move_by_offset(offset, random.uniform(-2, 2)).perform()
                time.sleep(pause)
            
            # Small random adjustments (simulating human uncertainty)
            if random.random() > 0.5:
                adjustment = random.uniform(-3, 3)
                action.move_by_offset(adjustment, 0).perform()
                time.sleep(random.uniform(0.05, 0.15))
            
            # Release
            time.sleep(random.uniform(0.1, 0.3))
            action.release().perform()
            
            log_action("Slide movement completed", "SUCCESS")
            return True
            
        except Exception as e:
            log_action(f"Error performing slide: {e}", "ERROR")
            return False
    
    def verify_solution(self):
        """
        Verify if captcha was solved successfully
        
        Returns:
            bool: True if solved, False otherwise
        """
        try:
            time.sleep(self.config.VERIFICATION_DELAY)
            
            # Check for success indicator
            success_elements = self.driver.find_elements(By.CSS_SELECTOR, self.config.SUCCESS_SELECTOR)
            if success_elements:
                log_action("Captcha solved successfully!", "SUCCESS")
                return True
            
            # Check for failure indicator
            failure_elements = self.driver.find_elements(By.CSS_SELECTOR, self.config.FAILURE_SELECTOR)
            if failure_elements:
                log_action("Captcha solving failed", "WARNING")
                return False
            
            # If no clear indicator, assume success
            log_action("No clear verification - assuming success", "INFO")
            return True
            
        except Exception as e:
            log_action(f"Error verifying solution: {e}", "WARNING")
            return False
    
    def solve(self, max_retries=3):
        """
        Main method to solve the captcha
        
        Args:
            max_retries: Maximum number of retry attempts
            
        Returns:
            bool: True if solved, False otherwise
        """
        for attempt in range(1, max_retries + 1):
            log_action(f"\n{'='*50}")
            log_action(f"Attempt {attempt}/{max_retries}")
            log_action(f"{'='*50}\n")
            
            try:
                # Step 1: Wait for captcha
                if not self.wait_for_captcha():
                    continue
                
                # Step 2: Extract images
                bg_path, piece_path = self.extract_captcha_images()
                if not bg_path or not piece_path:
                    continue
                
                # Step 3: Calculate distance
                distance = self.calculate_slide_distance(bg_path, piece_path)
                if not distance:
                    continue
                
                # Step 4: Perform slide
                if not self.perform_slide(distance):
                    continue
                
                # Step 5: Verify solution
                if self.verify_solution():
                    log_action(f"\n{'='*50}")
                    log_action("CAPTCHA SOLVED SUCCESSFULLY!", "SUCCESS")
                    log_action(f"{'='*50}\n")
                    return True
                
                # If not successful, retry
                if attempt < max_retries:
                    log_action(f"Retrying in {self.config.RETRY_DELAY} seconds...")
                    time.sleep(self.config.RETRY_DELAY)
                    
            except Exception as e:
                log_action(f"Unexpected error in attempt {attempt}: {e}", "ERROR")
                if attempt < max_retries:
                    time.sleep(self.config.RETRY_DELAY)
        
        log_action(f"\nFailed to solve captcha after {max_retries} attempts", "ERROR")
        return False
    
    def close(self):
        """Close the browser and cleanup"""
        if self.driver:
            self.driver.quit()
            log_action("Browser closed")


if __name__ == "__main__":
    # Example usage
    solver = CaptchaSolver()
    
    try:
        # Navigate to page with captcha
        solver.driver.get("https://example.com/captcha-page")
        
        # Solve the captcha
        success = solver.solve()
        
        if success:
            print("✓ Captcha solved! You can now proceed with your automation.")
        else:
            print("✗ Failed to solve captcha. Please check configuration and try again.")
            
    finally:
        solver.close()
