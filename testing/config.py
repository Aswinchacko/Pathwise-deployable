"""
Test Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

class TestConfig:
    # Application URLs
    BASE_URL = os.getenv("BASE_URL", "http://localhost:5173")
    LOGIN_URL = f"{BASE_URL}/login"
    
    # Test User Credentials
    GOOGLE_EMAIL = "Aswinchackofficial@gmail.com"
    GOOGLE_PASSWORD = os.getenv("GOOGLE_PASSWORD", "")  # Set in .env file
    
    # Timeouts (in seconds)
    IMPLICIT_WAIT = 10
    EXPLICIT_WAIT = 20
    PAGE_LOAD_TIMEOUT = 30
    
    # Chrome Options
    HEADLESS = os.getenv("HEADLESS", "False").lower() == "true"
    WINDOW_SIZE = "1920,1080"
    
    # Screenshots
    SCREENSHOT_DIR = "testing/screenshots"
    
    @classmethod
    def create_screenshot_dir(cls):
        os.makedirs(cls.SCREENSHOT_DIR, exist_ok=True)

