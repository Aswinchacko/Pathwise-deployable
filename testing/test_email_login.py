"""
Email/Password Login Test
"""
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
from config import TestConfig
from page_objects.login_page import LoginPage

class TestEmailLogin:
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
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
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
    
    def test_login_page_elements(self):
        """Test: Verify all login page elements are present"""
        print("\n[TEST] Checking login page elements...")
        
        self.login_page.navigate()
        time.sleep(2)
        
        # Check email input
        assert self.login_page.is_element_visible(
            *self.login_page.EMAIL_INPUT
        ), "Email input should be visible"
        
        # Check password input
        assert self.login_page.is_element_visible(
            *self.login_page.PASSWORD_INPUT
        ), "Password input should be visible"
        
        # Check submit button
        assert self.login_page.is_element_visible(
            *self.login_page.SUBMIT_BUTTON
        ), "Submit button should be visible"
        
        # Check Google button
        assert self.login_page.is_element_visible(
            *self.login_page.GOOGLE_SIGNIN_BUTTON
        ), "Google Sign-In button should be visible"
        
        print("[PASS] All login page elements are present")
    
    def test_login_with_empty_fields(self):
        """Test: Login with empty fields should show validation"""
        print("\n[TEST] Testing empty field validation...")
        
        self.login_page.navigate()
        time.sleep(1)
        
        # Try to submit empty form
        self.login_page.click(*self.login_page.SUBMIT_BUTTON)
        time.sleep(2)
        
        self.login_page.take_screenshot("empty_fields_validation")
        
        # Should still be on login page
        assert "/login" in self.driver.current_url, \
            "Should remain on login page with empty fields"
        
        print("[PASS] Form validation working for empty fields")
    
    def test_login_with_invalid_email(self):
        """Test: Login with invalid email format"""
        print("\n[TEST] Testing invalid email format...")
        
        self.login_page.navigate()
        time.sleep(1)
        
        # Enter invalid email
        self.login_page.input_text(
            *self.login_page.EMAIL_INPUT, 
            "invalid-email"
        )
        self.login_page.input_text(
            *self.login_page.PASSWORD_INPUT, 
            "password123"
        )
        
        self.login_page.take_screenshot("invalid_email_format")
        self.login_page.click(*self.login_page.SUBMIT_BUTTON)
        time.sleep(2)
        
        # Should show error or validation
        assert "/login" in self.driver.current_url, \
            "Should remain on login page with invalid email"
        
        print("[PASS] Invalid email format handled correctly")

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--html=testing/report_email_login.html"])

