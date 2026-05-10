"""
Login Page Object
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from .base_page import BasePage
import time

class LoginPage(BasePage):
    # Locators
    EMAIL_INPUT = (By.ID, "email")
    PASSWORD_INPUT = (By.ID, "password")
    REMEMBER_ME_CHECKBOX = (By.NAME, "rememberMe")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    GOOGLE_SIGNIN_BUTTON = (By.ID, "google-signin-button")
    GITHUB_BUTTON = (By.CSS_SELECTOR, ".social-btn.github")
    LINKEDIN_BUTTON = (By.CSS_SELECTOR, ".social-btn.linkedin")
    ERROR_MESSAGE = (By.CSS_SELECTOR, ".error-message")
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, ".success-message")
    FORGOT_PASSWORD_LINK = (By.CSS_SELECTOR, "a[href='/forgot-password']")
    SIGNUP_LINK = (By.CSS_SELECTOR, "a[href='/register']")
    
    # Google OAuth Locators
    GOOGLE_EMAIL_INPUT = (By.ID, "identifierId")
    GOOGLE_NEXT_BUTTON = (By.ID, "identifierNext")
    GOOGLE_PASSWORD_INPUT = (By.NAME, "Passwd")
    GOOGLE_PASSWORD_NEXT = (By.ID, "passwordNext")
    
    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.url = f"{base_url}/login"
    
    def navigate(self):
        """Navigate to login page"""
        self.driver.get(self.url)
        print(f"Navigated to: {self.url}")
        self.take_screenshot("01_login_page")
    
    def login_with_email(self, email, password, remember_me=False):
        """Login using email and password"""
        self.input_text(*self.EMAIL_INPUT, email)
        self.input_text(*self.PASSWORD_INPUT, password)
        
        if remember_me:
            self.click(*self.REMEMBER_ME_CHECKBOX)
        
        self.take_screenshot("02_before_submit")
        self.click(*self.SUBMIT_BUTTON)
        print("Login form submitted")
    
    def click_google_signin(self):
        """Click Google Sign-In button"""
        print("Waiting for Google Sign-In button...")
        time.sleep(2)  # Wait for Google button to render
        
        # The Google button is rendered inside a div with id="google-signin-button"
        # We need to click the actual button element inside it
        google_container = self.find_element(*self.GOOGLE_SIGNIN_BUTTON)
        self.take_screenshot("03_google_button_found")
        
        # Try to find the button within the container
        try:
            # Google renders an iframe inside the container
            iframe = google_container.find_element(By.TAG_NAME, "iframe")
            self.driver.switch_to.frame(iframe)
            
            # Click the actual Google sign-in button inside the iframe
            google_btn = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='button']"))
            )
            self.take_screenshot("04_before_google_click")
            google_btn.click()
            print("Clicked Google Sign-In button")
            
            # Switch back to main content
            self.driver.switch_to.default_content()
        except Exception as e:
            print(f"Error clicking Google button: {e}")
            # Try alternative method - click the container itself
            self.driver.execute_script("arguments[0].click();", google_container)
            print("Clicked Google container using JavaScript")
    
    def handle_google_oauth(self, email, password):
        """Handle Google OAuth popup/redirect"""
        print("Handling Google OAuth...")
        
        # Wait for Google login page to load
        time.sleep(3)
        
        # Switch to Google OAuth window if it's a popup
        if len(self.driver.window_handles) > 1:
            self.switch_to_window(-1)
            print("Switched to Google OAuth popup")
        
        self.take_screenshot("05_google_oauth_page")
        
        try:
            # Enter email
            print(f"Entering email: {email}")
            email_input = self.wait.until(
                EC.presence_of_element_located(self.GOOGLE_EMAIL_INPUT)
            )
            email_input.clear()
            email_input.send_keys(email)
            self.take_screenshot("06_email_entered")
            
            # Click Next
            next_button = self.find_clickable_element(*self.GOOGLE_NEXT_BUTTON)
            next_button.click()
            print("Clicked Next after email")
            time.sleep(2)
            
            self.take_screenshot("07_password_page")
            
            # Enter password
            print("Entering password...")
            password_input = self.wait.until(
                EC.presence_of_element_located(self.GOOGLE_PASSWORD_INPUT)
            )
            password_input.clear()
            password_input.send_keys(password)
            self.take_screenshot("08_password_entered")
            
            # Click Next
            password_next = self.find_clickable_element(*self.GOOGLE_PASSWORD_NEXT)
            password_next.click()
            print("Clicked Next after password")
            
            # Wait for redirect back to app
            time.sleep(5)
            self.take_screenshot("09_after_google_login")
            
        except Exception as e:
            print(f"Error during Google OAuth: {e}")
            self.take_screenshot("error_google_oauth")
            raise
    
    def login_with_google(self, email, password):
        """Complete Google OAuth login flow"""
        self.click_google_signin()
        self.handle_google_oauth(email, password)
        
        # Switch back to main window if needed
        if len(self.driver.window_handles) > 1:
            self.driver.switch_to.window(self.driver.window_handles[0])
        
        # Wait for successful login redirect
        print("Waiting for login success...")
        time.sleep(3)
        self.take_screenshot("10_login_complete")
    
    def is_login_successful(self):
        """Check if login was successful by checking URL"""
        current_url = self.get_current_url()
        return "/dashboard" in current_url or "/admin" in current_url
    
    def get_error_message(self):
        """Get error message if present"""
        if self.is_element_visible(*self.ERROR_MESSAGE, timeout=2):
            return self.get_text(*self.ERROR_MESSAGE)
        return None
    
    def click_github_login(self):
        """Click GitHub login button"""
        self.click(*self.GITHUB_BUTTON)
    
    def click_linkedin_login(self):
        """Click LinkedIn login button"""
        self.click(*self.LINKEDIN_BUTTON)

