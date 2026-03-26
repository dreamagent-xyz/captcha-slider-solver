#!/usr/bin/env python3
"""
Custom Configuration Example
Shows how to customize solver behavior for specific needs
"""

from solver import CaptchaSolver
from config import CaptchaConfig
import os

# Create custom configuration
config = CaptchaConfig()

# Browser settings
config.HEADLESS = True  # Run without UI (faster)
config.BROWSER = 'chrome'

# Captcha selectors (adjust for your target site)
config.SLIDER_SELECTOR = '#slider-handle'
config.BACKGROUND_SELECTOR = 'canvas.captcha-bg'
config.PIECE_SELECTOR = 'canvas.captcha-piece'
config.SUCCESS_SELECTOR = '.captcha-success-message'
config.FAILURE_SELECTOR = '.captcha-error'

# Distance calculation adjustments
config.DISTANCE_SCALE_FACTOR = 1.1  # Multiply calculated distance
config.DISTANCE_OFFSET = -5  # Subtract 5 pixels from result

# Movement behavior
config.USE_BEZIER_CURVE = True  # Smooth, curved movements
config.ADD_OVERSHOOT = True  # Overshoot then correct (more human-like)
config.OVERSHOOT_PIXELS = 3
config.RANDOMNESS = 0.4  # Amount of random variation

# Retry settings
config.MAX_RETRIES = 5
config.RETRY_DELAY = 3  # seconds
config.VERIFICATION_DELAY = 2.0

# Proxy settings (optional)
if os.getenv('USE_PROXY') == 'true':
    config.USE_PROXY = True
    config.PROXY_ADDRESS = os.getenv('PROXY_IP', '123.45.67.89')
    config.PROXY_PORT = int(os.getenv('PROXY_PORT', '8080'))

# Debug settings
config.SAVE_DEBUG_IMAGES = True
config.LOG_LEVEL = 'DEBUG'

# Initialize solver with custom config
solver = CaptchaSolver(config=config)

try:
    solver.driver.get('https://your-target-site.com')
    
    if solver.solve():
        print("Success! Proceeding...")
        # Your automation code here
    else:
        print("Failed to solve")
        
finally:
    solver.close()
