"""
Base Page Object
"""
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
from datetime import datetime

class BasePage:
    def __init__(self, driver, timeout=20):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
    
    def find_element(self, by, value):
        """Find element with explicit wait"""
        try:
            return self.wait.until(EC.presence_of_element_located((by, value)))
        except TimeoutException:
            raise TimeoutException(f"Element not found: {by}={value}")
    
    def find_clickable_element(self, by, value):
        """Find clickable element with explicit wait"""
        try:
            return self.wait.until(EC.element_to_be_clickable((by, value)))
        except TimeoutException:
            raise TimeoutException(f"Element not clickable: {by}={value}")
    
    def click(self, by, value):
        """Click element"""
        element = self.find_clickable_element(by, value)
        element.click()
    
    def input_text(self, by, value, text):
        """Input text into element"""
        element = self.find_element(by, value)
        element.clear()
        element.send_keys(text)
    
    def get_text(self, by, value):
        """Get text from element"""
        element = self.find_element(by, value)
        return element.text
    
    def is_element_visible(self, by, value, timeout=5):
        """Check if element is visible"""
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.visibility_of_element_located((by, value)))
            return True
        except TimeoutException:
            return False
    
    def wait_for_url_contains(self, text, timeout=None):
        """Wait for URL to contain text"""
        timeout = timeout or self.timeout
        wait = WebDriverWait(self.driver, timeout)
        wait.until(EC.url_contains(text))
    
    def take_screenshot(self, name):
        """Take screenshot"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_path = f"testing/screenshots/{name}_{timestamp}.png"
        os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
        self.driver.save_screenshot(screenshot_path)
        print(f"Screenshot saved: {screenshot_path}")
        return screenshot_path
    
    def switch_to_window(self, window_index=-1):
        """Switch to window by index (default: last window)"""
        windows = self.driver.window_handles
        self.driver.switch_to.window(windows[window_index])
    
    def get_current_url(self):
        """Get current URL"""
        return self.driver.current_url

