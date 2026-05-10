"""
Navigation Tests
"""
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
from config import TestConfig
from page_objects.login_page import LoginPage

class TestNavigation:
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test - runs before each test"""
        print("\n" + "="*50)
        print("Setting up Chrome WebDriver...")
        print("="*50)
        
        # Create screenshot directory
        TestConfig.create_screenshot_dir()
        
        # Chrome options
        chrome_options = Options()
        if TestConfig.HEADLESS:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument(f"--window-size={TestConfig.WINDOW_SIZE}")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Set timeouts
        self.driver.implicitly_wait(TestConfig.IMPLICIT_WAIT)
        self.driver.set_page_load_timeout(TestConfig.PAGE_LOAD_TIMEOUT)
        
        # Initialize page object
        self.login_page = LoginPage(self.driver, TestConfig.BASE_URL)
        
        yield
        
        # Teardown
        print("\n" + "="*50)
        print("Tearing down WebDriver...")
        print("="*50)
        time.sleep(2)
        self.driver.quit()
    
    def test_navigate_to_login(self):
        """Test: Navigate to login page"""
        print("\n[TEST] Navigating to login page...")
        
        self.login_page.navigate()
        time.sleep(2)
        
        # Verify URL
        assert "/login" in self.driver.current_url, \
            "Should be on /login route"
        
        # Verify page title or heading
        assert "Welcome Back" in self.driver.page_source, \
            "Login page heading should be visible"
        
        self.login_page.take_screenshot("login_page_loaded")
        print("[PASS] Successfully navigated to login page")
    
    def test_navigate_to_register_from_login(self):
        """Test: Navigate to register page from login"""
        print("\n[TEST] Navigating to register page...")
        
        self.login_page.navigate()
        time.sleep(2)
        
        # Click sign up link
        self.login_page.click(*self.login_page.SIGNUP_LINK)
        time.sleep(2)
        
        # Verify we're on register page
        assert "/register" in self.driver.current_url, \
            "Should be on /register route"
        
        self.login_page.take_screenshot("register_page")
        print("[PASS] Successfully navigated to register page")
    
    def test_forgot_password_link(self):
        """Test: Forgot password link navigation"""
        print("\n[TEST] Testing forgot password link...")
        
        self.login_page.navigate()
        time.sleep(2)
        
        # Click forgot password
        self.login_page.click(*self.login_page.FORGOT_PASSWORD_LINK)
        time.sleep(2)
        
        # Verify navigation
        assert "/forgot-password" in self.driver.current_url, \
            "Should navigate to forgot password page"
        
        self.login_page.take_screenshot("forgot_password_page")
        print("[PASS] Forgot password link works correctly")

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--html=testing/report_navigation.html"])

