#!/usr/bin/env python3
"""
Integration Examples
Shows how to integrate the solver with other frameworks
"""

import time
from solver import CaptchaSolver
from config import get_config

# ========== Example 1: Using with existing Selenium driver ==========

def use_with_existing_driver():
    """Use solver with your own Selenium driver"""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    
    # Create your own driver with custom settings
    options = Options()
    options.add_argument('--start-maximized')
    options.add_argument('--disable-notifications')
    driver = webdriver.Chrome(options=options)
    
    # Pass your driver to the solver
    solver = CaptchaSolver(driver=driver)
    
    try:
        driver.get('https://example.com')
        
        # Do some actions that trigger captcha
        # ...
        
        # Solve captcha when it appears
        if solver.solve():
            # Continue your automation
            pass
    finally:
        driver.quit()


# ========== Example 2: Multiple captchas on same page ==========

def solve_multiple_captchas():
    """Handle multiple captchas sequentially"""
    solver = CaptchaSolver()
    
    try:
        solver.driver.get('https://example.com')
        
        # Solve first captcha
        print("Solving first captcha...")
        solver.config.SLIDER_SELECTOR = '.captcha-1 .slider'
        solver.config.BACKGROUND_SELECTOR = '.captcha-1 .bg'
        solver.config.PIECE_SELECTOR = '.captcha-1 .piece'
        solver.solve()
        
        time.sleep(2)
        
        # Solve second captcha
        print("Solving second captcha...")
        solver.config.SLIDER_SELECTOR = '.captcha-2 .slider'
        solver.config.BACKGROUND_SELECTOR = '.captcha-2 .bg'
        solver.config.PIECE_SELECTOR = '.captcha-2 .piece'
        solver.solve()
        
        print("All captchas solved!")
        
    finally:
        solver.close()


# ========== Example 3: GeeTest captcha ==========

def solve_geetest_captcha():
    """Solve GeeTest captcha (pre-configured)"""
    # Use pre-configured GeeTest settings
    config = get_config('geetest')
    solver = CaptchaSolver(config=config)
    
    try:
        solver.driver.get('https://site-with-geetest.com')
        
        if solver.solve():
            print("GeeTest captcha solved!")
        
    finally:
        solver.close()


# ========== Example 4: Error handling and retries ==========

def robust_solving():
    """Robust solving with comprehensive error handling"""
    solver = CaptchaSolver()
    max_attempts = 3
    
    try:
        solver.driver.get('https://example.com')
        
        for attempt in range(1, max_attempts + 1):
            print(f"Attempt {attempt}/{max_attempts}")
            
            try:
                if solver.solve(max_retries=2):
                    print("Success!")
                    break
                else:
                    print("Solve failed, retrying...")
                    
                    # Refresh page if captcha failed
                    if attempt < max_attempts:
                        solver.driver.refresh()
                        time.sleep(3)
                        
            except Exception as e:
                print(f"Error on attempt {attempt}: {e}")
                
                if attempt < max_attempts:
                    # Try to recover
                    solver.driver.refresh()
                    time.sleep(3)
                else:
                    raise
        
    finally:
        solver.close()


# ========== Example 5: Conditional solving ==========

def conditional_solving():
    """Only solve captcha if it appears"""
    from selenium.common.exceptions import NoSuchElementException
    
    solver = CaptchaSolver()
    
    try:
        solver.driver.get('https://example.com')
        
        # Click something that might trigger captcha
        # ...
        
        # Check if captcha appeared
        try:
            captcha = solver.driver.find_element('css selector', '.captcha-container')
            print("Captcha detected, solving...")
            solver.solve()
        except NoSuchElementException:
            print("No captcha, proceeding normally")
        
    finally:
        solver.close()


if __name__ == '__main__':
    # Run examples
    print("Choose an example to run:")
    print("1. Use with existing driver")
    print("2. Solve multiple captchas")
    print("3. Solve GeeTest captcha")
    print("4. Robust solving")
    print("5. Conditional solving")
    
    choice = input("Enter choice (1-5): ")
    
    examples = {
        '1': use_with_existing_driver,
        '2': solve_multiple_captchas,
        '3': solve_geetest_captcha,
        '4': robust_solving,
        '5': conditional_solving,
    }
    
    example_func = examples.get(choice)
    if example_func:
        example_func()
    else:
        print("Invalid choice")
