#!/usr/bin/env python3
"""
Utility Functions - Helper functions for captcha solver
Includes Base64 handling, image downloads, logging, and more
"""

import base64
import os
import re
import requests
import time
from datetime import datetime
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager


# ==================== LOGGING FUNCTIONS ====================

LOG_COLORS = {
    'DEBUG': '\033[36m',     # Cyan
    'INFO': '\033[37m',      # White
    'SUCCESS': '\033[92m',   # Green
    'WARNING': '\033[93m',   # Yellow
    'ERROR': '\033[91m',     # Red
    'RESET': '\033[0m'       # Reset
}


def log_action(message, level='INFO'):
    """
    Log an action with timestamp and color coding
    
    Args:
        message: Message to log
        level: Log level (DEBUG, INFO, SUCCESS, WARNING, ERROR)
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    color = LOG_COLORS.get(level.upper(), LOG_COLORS['INFO'])
    reset = LOG_COLORS['RESET']
    
    log_message = f"{color}[{timestamp}] [{level}] {message}{reset}"
    print(log_message)
    
    # Also log to file if configured
    log_to_file(f"[{timestamp}] [{level}] {message}")


def log_to_file(message, log_file='captcha_solver.log'):
    """
    Write log message to file
    
    Args:
        message: Message to write
        log_file: Path to log file
    """
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(message + '\n')
    except Exception:
        pass  # Silently fail if logging to file fails


# ==================== IMAGE PROCESSING ====================

def is_base64(src):
    """
    Check if image source is Base64 encoded
    
    Args:
        src: Image source string
        
    Returns:
        bool: True if Base64, False otherwise
    """
    if not src:
        return False
    return src.startswith('data:image')


def save_base64_image(base64_str, filename, output_dir='temp_captcha_images'):
    """
    Decode and save Base64 image
    
    Args:
        base64_str: Base64 encoded image string
        filename: Output filename
        output_dir: Output directory
        
    Returns:
        str: Path to saved image or None
    """
    try:
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Extract Base64 data
        # Format: data:image/png;base64,iVBORw0KG...
        match = re.search(r'base64,(.*)', base64_str)
        if not match:
            log_action("Invalid Base64 format", "ERROR")
            return None
        
        base64_data = match.group(1)
        
        # Decode Base64
        image_data = base64.b64decode(base64_data)
        
        # Save to file
        output_path = os.path.join(output_dir, filename)
        with open(output_path, 'wb') as f:
            f.write(image_data)
        
        log_action(f"Base64 image saved: {output_path}")
        return output_path
        
    except Exception as e:
        log_action(f"Error saving Base64 image: {e}", "ERROR")
        return None


def download_image(url, filename, output_dir='temp_captcha_images'):
    """
    Download image from URL
    
    Args:
        url: Image URL
        filename: Output filename
        output_dir: Output directory
        
    Returns:
        str: Path to downloaded image or None
    """
    try:
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Download image
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Save to file
        output_path = os.path.join(output_dir, filename)
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        log_action(f"Image downloaded: {output_path}")
        return output_path
        
    except Exception as e:
        log_action(f"Error downloading image: {e}", "ERROR")
        return None


# ==================== SELENIUM SETUP ====================

def setup_driver(browser='chrome', headless=False, proxy=None):
    """
    Setup and configure Selenium WebDriver
    
    Args:
        browser: Browser type ('chrome' or 'firefox')
        headless: Run in headless mode
        proxy: Proxy configuration dict
        
    Returns:
        WebDriver: Configured WebDriver instance
    """
    log_action(f"Setting up {browser} driver...")
    
    if browser.lower() == 'chrome':
        options = ChromeOptions()
        
        # Basic options
        if headless:
            options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        # Anti-detection measures
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--disable-infobars')
        
        # User agent
        options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        )
        
        # Proxy settings
        if proxy:
            options.add_argument(f'--proxy-server={proxy}')
        
        # Create driver
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Execute CDP commands to hide automation
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            '''
        })
        
    elif browser.lower() == 'firefox':
        options = FirefoxOptions()
        
        if headless:
            options.add_argument('--headless')
        options.set_preference('dom.webdriver.enabled', False)
        options.set_preference('useAutomationExtension', False)
        
        if proxy:
            # Firefox proxy configuration
            host, port = proxy.split(':')
            options.set_preference('network.proxy.type', 1)
            options.set_preference('network.proxy.http', host)
            options.set_preference('network.proxy.http_port', int(port))
            options.set_preference('network.proxy.ssl', host)
            options.set_preference('network.proxy.ssl_port', int(port))
        
        service = FirefoxService(GeckoDriverManager().install())
        driver = webdriver.Firefox(service=service, options=options)
    
    else:
        raise ValueError(f"Unsupported browser: {browser}")
    
    # Set timeouts
    driver.set_page_load_timeout(30)
    driver.implicitly_wait(10)
    
    log_action(f"{browser.capitalize()} driver ready", "SUCCESS")
    return driver


# ==================== SCREENSHOT UTILITY ====================

def save_screenshot(driver, filename=None, output_dir='screenshots'):
    """
    Save screenshot of current page
    
    Args:
        driver: WebDriver instance
        filename: Output filename (auto-generated if None)
        output_dir: Output directory
        
    Returns:
        str: Path to screenshot or None
    """
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"screenshot_{timestamp}.png"
        
        output_path = os.path.join(output_dir, filename)
        driver.save_screenshot(output_path)
        
        log_action(f"Screenshot saved: {output_path}")
        return output_path
        
    except Exception as e:
        log_action(f"Error saving screenshot: {e}", "ERROR")
        return None


# ==================== FILE UTILITIES ====================

def cleanup_temp_files(directory='temp_captcha_images', age_hours=24):
    """
    Clean up old temporary files
    
    Args:
        directory: Directory to clean
        age_hours: Delete files older than this many hours
    """
    try:
        if not os.path.exists(directory):
            return
        
        current_time = time.time()
        cutoff_time = current_time - (age_hours * 3600)
        
        deleted_count = 0
        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            if os.path.isfile(filepath):
                file_time = os.path.getmtime(filepath)
                if file_time < cutoff_time:
                    os.remove(filepath)
                    deleted_count += 1
        
        if deleted_count > 0:
            log_action(f"Cleaned up {deleted_count} temporary files")
            
    except Exception as e:
        log_action(f"Error cleaning temp files: {e}", "WARNING")


def ensure_directory(directory):
    """
    Ensure directory exists, create if it doesn't
    
    Args:
        directory: Directory path
    """
    Path(directory).mkdir(parents=True, exist_ok=True)


# ==================== TIMING UTILITIES ====================

def random_delay(min_seconds=0.5, max_seconds=2.0):
    """
    Sleep for a random amount of time (human-like behavior)
    
    Args:
        min_seconds: Minimum sleep time
        max_seconds: Maximum sleep time
    """
    import random
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


# ==================== VALIDATION ====================

def validate_url(url):
    """
    Validate if string is a valid URL
    
    Args:
        url: URL string to validate
        
    Returns:
        bool: True if valid URL, False otherwise
    """
    pattern = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    return pattern.match(url) is not None


if __name__ == "__main__":
    # Test utilities
    log_action("Testing utility functions", "INFO")
    log_action("This is a success message", "SUCCESS")
    log_action("This is a warning message", "WARNING")
    log_action("This is an error message", "ERROR")
    
    print("\nURL validation tests:")
    print(f"https://example.com: {validate_url('https://example.com')}")
    print(f"invalid-url: {validate_url('invalid-url')}")
