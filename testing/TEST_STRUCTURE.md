# Test Structure Overview

## Directory Structure
```
testing/
│
├── config.py                      # Test configuration (URLs, timeouts, credentials)
├── requirements.txt               # Python dependencies
├── env_template.txt              # Environment variables template
│
├── page_objects/                 # Page Object Model
│   ├── __init__.py
│   ├── base_page.py             # Base page with common methods
│   └── login_page.py            # Login page specific methods
│
├── test_google_login.py         # Google OAuth login tests
├── test_email_login.py          # Email/password login tests  
├── test_navigation.py           # Navigation tests
│
├── test_suite_runner.py         # Run all tests with summary
├── run_tests.bat                # Windows: Run Google login tests
├── run_all_tests.bat            # Windows: Run all tests
│
├── README.md                     # Detailed documentation
├── QUICK_START.md               # Quick start guide
└── screenshots/                  # Auto-generated screenshots
```

## Test Files

### 1. test_google_login.py
**Purpose**: Test Google OAuth login flow

**Tests**:
- `test_navigate_to_login_page()` - Navigate to login page
- `test_google_login_button_present()` - Verify Google button exists
- `test_complete_google_oauth_login()` - Full Google OAuth flow
- `test_google_login_with_screenshots()` - Same with detailed screenshots

**Email Used**: `Aswinchackofficial@gmail.com`

### 2. test_email_login.py
**Purpose**: Test email/password login

**Tests**:
- `test_login_page_elements()` - Verify all page elements present
- `test_login_with_empty_fields()` - Test form validation
- `test_login_with_invalid_email()` - Test invalid email format

### 3. test_navigation.py
**Purpose**: Test navigation between pages

**Tests**:
- `test_navigate_to_login()` - Navigate to login
- `test_navigate_to_register_from_login()` - Login → Register
- `test_forgot_password_link()` - Test forgot password link

## Page Objects

### BasePage (base_page.py)
**Common methods for all pages**:
- `find_element()` - Find element with wait
- `find_clickable_element()` - Find clickable element
- `click()` - Click element
- `input_text()` - Input text
- `take_screenshot()` - Capture screenshot
- `switch_to_window()` - Switch browser windows
- `wait_for_url_contains()` - Wait for URL change

### LoginPage (login_page.py)
**Login-specific methods**:
- `navigate()` - Go to login page
- `login_with_email()` - Login with email/password
- `click_google_signin()` - Click Google button
- `handle_google_oauth()` - Handle OAuth flow
- `login_with_google()` - Complete Google login
- `is_login_successful()` - Check if logged in
- `get_error_message()` - Get error text

## Configuration (config.py)

```python
TestConfig:
    BASE_URL = "http://localhost:5173"
    LOGIN_URL = BASE_URL + "/login"
    GOOGLE_EMAIL = "Aswinchackofficial@gmail.com"
    GOOGLE_PASSWORD = from .env
    
    IMPLICIT_WAIT = 10 seconds
    EXPLICIT_WAIT = 20 seconds
    PAGE_LOAD_TIMEOUT = 30 seconds
    
    HEADLESS = False (can be set to True)
    WINDOW_SIZE = "1920,1080"
    SCREENSHOT_DIR = "testing/screenshots"
```

## How Tests Work

### Google Login Flow
1. Navigate to http://localhost:5173/login
2. Take screenshot of login page
3. Wait for Google Sign-In button to load
4. Click Google Sign-In button
5. Handle OAuth popup/redirect:
   - Enter email (Aswinchackofficial@gmail.com)
   - Click Next
   - Enter password
   - Click Next
6. Wait for redirect back to app
7. Verify redirect to /dashboard
8. Take final screenshot

### Screenshot Naming
- Format: `{name}_{timestamp}.png`
- Examples:
  - `01_login_page_20250121_143022.png`
  - `03_google_button_found_20250121_143025.png`
  - `10_login_complete_20250121_143045.png`

## Running Tests

### Method 1: Direct Python
```bash
python test_google_login.py
```

### Method 2: Pytest
```bash
pytest test_google_login.py -v -s
```

### Method 3: Batch File (Windows)
```bash
run_tests.bat
```

### Method 4: All Tests
```bash
run_all_tests.bat
# or
python test_suite_runner.py
```

## Dependencies

- **selenium**: Browser automation
- **webdriver-manager**: Auto-download ChromeDriver
- **pytest**: Test framework
- **pytest-html**: HTML reports
- **python-dotenv**: Environment variables

## Key Features

✓ Page Object Model (POM) pattern  
✓ Automatic screenshot capture  
✓ Explicit waits for stability  
✓ Reusable base page class  
✓ Environment-based configuration  
✓ HTML test reports  
✓ Multiple test runners  
✓ Comprehensive documentation  

## Extending Tests

### Add New Page Object:
1. Create `page_objects/new_page.py`
2. Inherit from `BasePage`
3. Define locators and methods

### Add New Test:
1. Create `test_new_feature.py`
2. Import page objects
3. Write test methods
4. Add to test suite runner

Example:
```python
from page_objects.dashboard_page import DashboardPage

def test_dashboard():
    dashboard = DashboardPage(driver, TestConfig.BASE_URL)
    dashboard.navigate()
    assert dashboard.is_loaded()
```

## Best Practices Used

1. **Page Object Model**: Separates UI structure from test logic
2. **Explicit Waits**: More reliable than implicit waits
3. **Screenshot on Key Steps**: Easy debugging
4. **Config File**: Single source of configuration
5. **Environment Variables**: Keep secrets secure
6. **Descriptive Names**: Clear test and method names
7. **Setup/Teardown**: Clean test environment
8. **Error Handling**: Try-catch with screenshots

