from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException
import time

# --- Configuration ---
URL = "http://localhost:5173"
USERNAME = "aswin@gmail.com"
PASSWORD = "Aswin@123"

# Initialize driver
driver = webdriver.Chrome()
driver.maximize_window()

try:
    # --- Login ---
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

    # --- Navigate to Roadmap page ---
    driver.get(f"{URL}/roadmap")
    time.sleep(2)

    # --- Complete first phase skills ---
    try:
        roadmap_container = driver.find_element(By.CLASS_NAME, "roadmap-container")
        first_phase = roadmap_container.find_elements(By.CLASS_NAME, "timeline-item")[0]
        skills = first_phase.find_elements(By.CLASS_NAME, "skill-checkbox")

        print("Completing first phase skills...")
        for skill in skills:
            try:
                if not skill.is_selected():
                    skill.click()
                    time.sleep(0.5)
            except ElementClickInterceptedException:
                print("Warning: Could not click a skill checkbox")

        # --- Wait for recommendations ---
        print("Waiting for project recommendations...")
        time.sleep(3)

        # --- Verify project recommendations modal ---
        try:
            # Look for the phase completion modal
            project_modal = driver.find_element(By.XPATH, "//div[contains(text(), 'Phase Completed!') or contains(text(), 'projects recommended')]")
            
            if project_modal.is_displayed():
                print("Project Recommendation Modal Test: PASS")
                
                # Check if modal is at top right
                location = project_modal.location
                size = driver.get_window_size()
                
                # Verify it's positioned towards the top right
                if location['x'] > size['width'] * 0.5:
                    print("Modal Position Test: PASS (Top Right)")
                else:
                    print("Modal Position Test: INFO (Not at top right)")
                
                # Look for project recommendation elements (divs, spans, etc.)
                project_elements = project_modal.find_elements(By.XPATH, ".//*[contains(text(), 'To-Do List App') or contains(text(), 'Weather Dash') or contains(text(), '+1 more')]")
                
                if len(project_elements) > 0:
                    print(f"Project Elements Found: {len(project_elements)}")
                    
                    # Test clicking first project element
                    first_project = project_elements[0]
                    project_text = first_project.text
                    print(f"First project element: {project_text}")
                    first_project.click()
                    time.sleep(1)
                    print(f"Successfully clicked project: {project_text}")
                else:
                    print("Project Recommendation Test: FAIL (No project elements in modal)")
            else:
                print("Project Recommendation Modal Test: FAIL (Modal not visible)")
                
        except NoSuchElementException:
            print("Project Recommendation Modal Test: FAIL (Modal not found)")
        except Exception as e:
            print(f"Project Recommendation Modal Test: FAIL (Error: {str(e)})")
            
    except NoSuchElementException as e:
        print(f"Roadmap Test: FAIL (Element not found: {str(e)})")
    except Exception as e:
        print(f"Roadmap Test: FAIL (Error: {str(e)})")
        
finally:
    # Clean up
    driver.quit()
