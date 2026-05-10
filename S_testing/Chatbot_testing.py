from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException
import time

# --- Configuration ---
URL = "http://localhost:5173"
USERNAME = "aswin@gmail.com"
PASSWORD = "Aswin@123"
TEST_MESSAGE = "Hello, can you help me with JavaScript?"

# Initialize driver
driver = webdriver.Chrome()
driver.maximize_window()

try:
    # --- Login ---
    print("Starting login...")
    driver.get(f"{URL}/login")
    time.sleep(2)
    driver.find_element(By.ID, "email").send_keys(USERNAME)
    driver.find_element(By.ID, "password").send_keys(PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit'].submit-btn").click()
    time.sleep(3)

    if driver.current_url == f"{URL}/dashboard":
        print("Login Test: PASS")
    else:
        print("Login Test: FAIL")
        driver.quit()
        exit()

    # --- Navigate to Chatbot page ---
    print("Navigating to chatbot...")
    driver.get(f"{URL}/chatbot")
    time.sleep(3)

    # --- Find chatbot elements ---
    try:
        # Look for chat input field
        chat_input = driver.find_element(By.CSS_SELECTOR, "input[type='text'], textarea, [contenteditable='true']")
        print("Chat Input Found: PASS")
        
        # Type test message
        print(f"Typing message: {TEST_MESSAGE}")
        chat_input.clear()
        chat_input.send_keys(TEST_MESSAGE)
        time.sleep(1)
        
        # Look for send button with multiple selectors
        send_button = None
        selectors = [
            "button[type='submit']",
            ".send-btn",
            ".chat-send", 
            "[data-testid='send-button']",
            "button[aria-label='Send']",
            "button[title='Send']",
            "button[class*='send']",
            "button[id*='send']"
        ]
        
        # Also try XPath selectors for text content
        xpath_selectors = [
            "//button[contains(text(), 'Send')]",
            "//button[contains(text(), 'Send Message')]",
            "//input[@type='submit']",
            "//button[@type='submit']"
        ]
        
        # Try CSS selectors first
        for selector in selectors:
            try:
                send_button = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"Send Button Found: PASS (using CSS selector: {selector})")
                break
            except NoSuchElementException:
                continue
        
        # Try XPath selectors if CSS didn't work
        if not send_button:
            for xpath in xpath_selectors:
                try:
                    send_button = driver.find_element(By.XPATH, xpath)
                    print(f"Send Button Found: PASS (using XPath: {xpath})")
                    break
                except NoSuchElementException:
                    continue
        
        if send_button:
            # Click send button
            send_button.click()
            print("Message sent successfully")
        else:
            # Try pressing Enter key as fallback
            print("Send button not found, trying Enter key...")
            chat_input.send_keys(Keys.RETURN)
            print("Message sent via Enter key")
        time.sleep(3)  # Wait for response
        
        # --- Check for chatbot response ---
        try:
            # Look for response elements (messages, chat bubbles, etc.)
            response_elements = driver.find_elements(By.CSS_SELECTOR, ".chat-message, .message, .response, .bot-message, .ai-message")
            
            if len(response_elements) > 0:
                print("Chatbot Response Test: PASS")
                print(f"Number of response elements: {len(response_elements)}")
                
                # Get the latest response
                latest_response = response_elements[-1]
                response_text = latest_response.text
                print(f"Latest response: {response_text[:100]}...")
                
                # Check if response contains meaningful content
                if len(response_text.strip()) > 10:
                    print("Response Content Test: PASS (Meaningful response)")
                else:
                    print("Response Content Test: FAIL (Empty or too short response)")
                    
            else:
                print("Chatbot Response Test: FAIL (No response elements found)")
                
        except NoSuchElementException:
            print("Chatbot Response Test: FAIL (Response elements not found)")
        except Exception as e:
            print(f"Chatbot Response Test: FAIL (Error: {str(e)})")
            
    except NoSuchElementException as e:
        print(f"Chatbot Interface Test: FAIL (Element not found: {str(e)})")
    except Exception as e:
        print(f"Chatbot Interface Test: FAIL (Error: {str(e)})")
        
finally:
    # Clean up
    print("Cleaning up...")
    driver.quit()
