"""
Google OAuth Login Test
"""
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
from config import TestConfig
from page_objects.login_page import LoginPage

class TestGoogleLogin:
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
        
        # Teardown - runs after each test
        print("\n" + "="*50)
        print("Tearing down WebDriver...")
        print("="*50)
        time.sleep(2)  # Brief pause before closing
        self.driver.quit()
    
    def test_navigate_to_login_page(self):
        """Test: Navigate to login page"""
        print("\n[TEST] Navigating to login page...")
        
        self.login_page.navigate()
        
        # Verify we're on the login page
        assert "/login" in self.driver.current_url, "Should be on login page"
        assert "Welcome Back" in self.driver.page_source, "Login page should be visible"
        
        print("[PASS] Successfully navigated to login page")
    
    def test_google_login_button_present(self):
        """Test: Verify Google Sign-In button is present"""
        print("\n[TEST] Checking Google Sign-In button...")
        
        self.login_page.navigate()
        
        # Check if Google button container exists
        assert self.login_page.is_element_visible(
            *self.login_page.GOOGLE_SIGNIN_BUTTON, 
            timeout=10
        ), "Google Sign-In button should be visible"
        
        print("[PASS] Google Sign-In button is present")
    
    def test_complete_google_oauth_login(self):
        """Test: Complete Google OAuth login flow"""
        print("\n[TEST] Testing complete Google OAuth login...")
        
        if not TestConfig.GOOGLE_PASSWORD:
            pytest.skip("GOOGLE_PASSWORD not set in environment variables")
        
        # Navigate to login page
        self.login_page.navigate()
        time.sleep(2)
        
        # Perform Google login
        try:
            self.login_page.login_with_google(
                TestConfig.GOOGLE_EMAIL,
                TestConfig.GOOGLE_PASSWORD
            )
            
            # Wait for redirect
            time.sleep(5)
            
            # Verify login success
            assert self.login_page.is_login_successful(), \
                "Should redirect to dashboard after successful login"
            
            print("[PASS] Google OAuth login successful!")
            
        except Exception as e:
            print(f"[FAIL] Google login failed: {e}")
            self.login_page.take_screenshot("final_error")
            raise
    
    def test_google_login_with_screenshots(self):
        """Test: Google login with detailed screenshots at each step"""
        print("\n[TEST] Google login with step-by-step screenshots...")
        
        if not TestConfig.GOOGLE_PASSWORD:
            pytest.skip("GOOGLE_PASSWORD not set in environment variables")
        
        try:
            # Step 1: Navigate
            print("Step 1: Navigating to login page...")
            self.login_page.navigate()
            time.sleep(2)
            
            # Step 2: Click Google button
            print("Step 2: Clicking Google Sign-In button...")
            self.login_page.click_google_signin()
            time.sleep(3)
            
            # Step 3: Handle OAuth
            print("Step 3: Handling Google OAuth...")
            self.login_page.handle_google_oauth(
                TestConfig.GOOGLE_EMAIL,
                TestConfig.GOOGLE_PASSWORD
            )
            
            # Step 4: Verify success
            print("Step 4: Verifying login success...")
            time.sleep(5)
            self.login_page.take_screenshot("final_success")
            
            current_url = self.login_page.get_current_url()
            print(f"Final URL: {current_url}")
            
            assert self.login_page.is_login_successful(), \
                f"Expected dashboard URL, got: {current_url}"
            
            print("[PASS] Google OAuth login completed successfully!")
            
        except Exception as e:
            print(f"[FAIL] Test failed: {e}")
            self.login_page.take_screenshot("test_failure")
            raise

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--html=testing/report.html"])

