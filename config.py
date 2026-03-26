#!/usr/bin/env python3
"""
Configuration File - Site-specific selectors & settings
Customize these settings for different captcha implementations
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class CaptchaConfig:
    """
    Configuration class for captcha solver
    Customize these values for your specific captcha implementation
    """
    
    # ==================== SELENIUM SETTINGS ====================
    
    # Browser settings
    HEADLESS: bool = os.getenv('HEADLESS', 'False').lower() == 'true'
    BROWSER: str = os.getenv('BROWSER', 'chrome')  # chrome, firefox, edge
    WINDOW_SIZE: tuple = (1920, 1080)
    
    # Timeouts
    WAIT_TIMEOUT: int = 10  # seconds
    PAGE_LOAD_TIMEOUT: int = 30  # seconds
    SCRIPT_TIMEOUT: int = 30  # seconds
    
    # ==================== CAPTCHA SELECTORS ====================
    
    # CSS selectors for captcha elements
    # IMPORTANT: Customize these for your target website
    SLIDER_SELECTOR: str = '.slider-button'  # The draggable slider element
    BACKGROUND_SELECTOR: str = '.captcha-background img'  # Background image
    PIECE_SELECTOR: str = '.captcha-piece img'  # Slider piece image
    
    # Success/failure indicators
    SUCCESS_SELECTOR: str = '.captcha-success'  # Element shown on success
    FAILURE_SELECTOR: str = '.captcha-failed'  # Element shown on failure
    
    # ==================== DISTANCE CALCULATION ====================
    
    # Distance adjustment factors
    DISTANCE_SCALE_FACTOR: float = 1.0  # Multiply calculated distance by this
    DISTANCE_OFFSET: int = 0  # Add this offset to calculated distance (can be negative)
    
    # Minimum and maximum slider distances (safety bounds)
    MIN_DISTANCE: int = 10  # pixels
    MAX_DISTANCE: int = 350  # pixels
    
    # ==================== MOVEMENT SETTINGS ====================
    
    # Human-like movement parameters
    MOVEMENT_SPEED: float = 1.0  # Multiplier for movement speed (higher = faster)
    RANDOMNESS: float = 0.3  # Amount of random variation (0-1)
    
    # Trajectory settings
    USE_BEZIER_CURVE: bool = True  # Use smooth bezier curve for movement
    ADD_OVERSHOOT: bool = True  # Slightly overshoot then correct (more human-like)
    OVERSHOOT_PIXELS: int = 5  # How many pixels to overshoot
    
    # ==================== RETRY SETTINGS ====================
    
    MAX_RETRIES: int = 3  # Maximum solve attempts
    RETRY_DELAY: int = 2  # Seconds to wait between retries
    VERIFICATION_DELAY: float = 1.5  # Seconds to wait before checking success
    
    # ==================== IMAGE PROCESSING ====================
    
    # Image save locations
    TEMP_IMAGE_DIR: str = 'temp_captcha_images'
    SAVE_DEBUG_IMAGES: bool = True
    
    # Image processing thresholds
    TEMPLATE_MATCH_THRESHOLD: float = 0.5  # Template matching confidence (0-1)
    EDGE_DETECTION_THRESHOLD: tuple = (50, 150)  # Canny edge detection thresholds
    
    # ==================== PROXY SETTINGS ====================
    
    USE_PROXY: bool = os.getenv('USE_PROXY', 'False').lower() == 'true'
    PROXY_ADDRESS: Optional[str] = os.getenv('PROXY_ADDRESS', None)
    PROXY_PORT: Optional[int] = int(os.getenv('PROXY_PORT', 0)) if os.getenv('PROXY_PORT') else None
    PROXY_USERNAME: Optional[str] = os.getenv('PROXY_USERNAME', None)
    PROXY_PASSWORD: Optional[str] = os.getenv('PROXY_PASSWORD', None)
    
    # ==================== USER AGENT ====================
    
    USER_AGENT: str = (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
    
    # ==================== LOGGING ====================
    
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')  # DEBUG, INFO, WARNING, ERROR
    LOG_TO_FILE: bool = True
    LOG_FILE_PATH: str = 'captcha_solver.log'
    
    def __post_init__(self):
        """Validate configuration after initialization"""
        # Ensure temp directory exists
        os.makedirs(self.TEMP_IMAGE_DIR, exist_ok=True)
        
        # Validate distance bounds
        if self.MIN_DISTANCE >= self.MAX_DISTANCE:
            raise ValueError("MIN_DISTANCE must be less than MAX_DISTANCE")
        
        # Validate thresholds
        if not 0 <= self.TEMPLATE_MATCH_THRESHOLD <= 1:
            raise ValueError("TEMPLATE_MATCH_THRESHOLD must be between 0 and 1")
        
        if not 0 <= self.RANDOMNESS <= 1:
            raise ValueError("RANDOMNESS must be between 0 and 1")
    
    def get_proxy_dict(self):
        """
        Get proxy configuration as dictionary for Selenium
        
        Returns:
            dict: Proxy configuration or None
        """
        if not self.USE_PROXY or not self.PROXY_ADDRESS:
            return None
        
        proxy_dict = {
            'proxyType': 'MANUAL',
            'httpProxy': f"{self.PROXY_ADDRESS}:{self.PROXY_PORT}",
            'sslProxy': f"{self.PROXY_ADDRESS}:{self.PROXY_PORT}",
        }
        
        if self.PROXY_USERNAME and self.PROXY_PASSWORD:
            proxy_dict['httpProxy'] = (
                f"{self.PROXY_USERNAME}:{self.PROXY_PASSWORD}@"
                f"{self.PROXY_ADDRESS}:{self.PROXY_PORT}"
            )
            proxy_dict['sslProxy'] = proxy_dict['httpProxy']
        
        return proxy_dict


# ==================== SITE-SPECIFIC CONFIGS ====================

class GeeTestConfig(CaptchaConfig):
    """Configuration for GeeTest captchas"""
    SLIDER_SELECTOR = '.geetest_slider_button'
    BACKGROUND_SELECTOR = '.geetest_canvas_bg canvas'
    PIECE_SELECTOR = '.geetest_canvas_slice canvas'
    SUCCESS_SELECTOR = '.geetest_success'
    FAILURE_SELECTOR = '.geetest_fail'
    DISTANCE_SCALE_FACTOR = 1.1


class HCaptchaSliderConfig(CaptchaConfig):
    """Configuration for hCaptcha slider variants"""
    SLIDER_SELECTOR = '.slider'
    BACKGROUND_SELECTOR = '.challenge-view img'
    PIECE_SELECTOR = '.slider-piece img'
    SUCCESS_SELECTOR = '.success-message'
    FAILURE_SELECTOR = '.error-message'
    DISTANCE_SCALE_FACTOR = 1.0


class CustomCaptchaConfig(CaptchaConfig):
    """Template for custom captcha configurations"""
    # Override any settings specific to your captcha
    pass


# ==================== CONFIG FACTORY ====================

def get_config(captcha_type='default'):
    """
    Factory function to get appropriate config
    
    Args:
        captcha_type: Type of captcha ('default', 'geetest', 'hcaptcha', 'custom')
        
    Returns:
        CaptchaConfig: Configuration instance
    """
    configs = {
        'default': CaptchaConfig,
        'geetest': GeeTestConfig,
        'hcaptcha': HCaptchaSliderConfig,
        'custom': CustomCaptchaConfig,
    }
    
    config_class = configs.get(captcha_type.lower(), CaptchaConfig)
    return config_class()


if __name__ == "__main__":
    # Test configuration
    config = CaptchaConfig()
    print("Configuration loaded successfully")
    print(f"Headless mode: {config.HEADLESS}")
    print(f"Browser: {config.BROWSER}")
    print(f"Max retries: {config.MAX_RETRIES}")
