#!/usr/bin/env python3
"""
Basic Usage Example
Simple example of solving a captcha
"""

from solver import CaptchaSolver
from config import CaptchaConfig

# Create a basic config
config = CaptchaConfig()

# Customize for your target site
config.SLIDER_SELECTOR = '.slider-button'
config.BACKGROUND_SELECTOR = '.captcha-bg img'
config.PIECE_SELECTOR = '.captcha-piece img'

# Initialize solver
solver = CaptchaSolver(config=config)

try:
    # Navigate to the page with captcha
    solver.driver.get('https://example.com/captcha-page')
    
    # Solve the captcha
    success = solver.solve(max_retries=3)
    
    if success:
        print("✓ Captcha solved successfully!")
        print("You can now proceed with your automation.")
        
        # Continue with your automation here
        # e.g., fill forms, click buttons, etc.
        
    else:
        print("✗ Failed to solve captcha after 3 attempts")
        
finally:
    # Always close the browser
    solver.close()
