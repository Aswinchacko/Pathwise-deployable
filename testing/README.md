# Selenium Testing for PathWise

Automated testing suite for PathWise login functionality using Selenium WebDriver.

## Setup

### 1. Install Python Dependencies

```bash
cd testing
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the `testing` folder:

```bash
cp .env.template .env
```

Edit `.env` and add your Google password:

```env
BASE_URL=http://localhost:5173
GOOGLE_PASSWORD=your_actual_password
HEADLESS=False
```

### 3. Start the Application

Before running tests, make sure the PathWise application is running:

```bash
cd dashboard
npm run dev
```

The app should be running on `http://localhost:5173`

## Running Tests

### Run All Tests

```bash
cd testing
python test_google_login.py
```

### Run with Pytest

```bash
pytest test_google_login.py -v -s
```

### Run Specific Test

```bash
pytest test_google_login.py::TestGoogleLogin::test_complete_google_oauth_login -v -s
```

### Generate HTML Report

```bash
pytest test_google_login.py -v -s --html=report.html --self-contained-html
```

## Test Structure

```
testing/
├── config.py                    # Test configuration
├── page_objects/
│   ├── base_page.py            # Base page object class
│   └── login_page.py           # Login page object
├── test_google_login.py        # Google login tests
├── screenshots/                # Auto-generated screenshots
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Available Tests

### 1. `test_navigate_to_login_page`
- Navigates to the login page
- Verifies page loads correctly

### 2. `test_google_login_button_present`
- Checks if Google Sign-In button is present
- Verifies button is clickable

### 3. `test_complete_google_oauth_login`
- Complete Google OAuth flow
- Uses credentials from config
- Verifies successful login

### 4. `test_google_login_with_screenshots`
- Same as above but with detailed screenshots
- Useful for debugging

## Screenshots

All tests automatically capture screenshots at key points:
- Login page load
- Before form submission
- Google OAuth pages
- Success/Error states

Screenshots are saved in `testing/screenshots/` with timestamps.

## Configuration

Edit `config.py` to modify:
- Base URL
- Timeouts
- Window size
- Headless mode
- Screenshot directory

## Troubleshooting

### Google OAuth Issues

1. **Password not set**: Make sure `GOOGLE_PASSWORD` is in your `.env` file
2. **2FA enabled**: Google accounts with 2FA may require app-specific passwords
3. **reCAPTCHA**: Google may show CAPTCHA for automated logins - this is expected

### ChromeDriver Issues

The tests use `webdriver-manager` to automatically download the correct ChromeDriver version. If you encounter issues:

```bash
pip install --upgrade webdriver-manager
```

### Application Not Running

Make sure the dashboard is running:

```bash
cd dashboard
npm run dev
```

Verify it's accessible at `http://localhost:5173`

## Page Object Model

This test suite uses the Page Object Model (POM) pattern:

- **BasePage**: Common methods for all pages
- **LoginPage**: Login-specific methods and locators

Benefits:
- Maintainable code
- Reusable components
- Easy to update when UI changes

## Adding More Tests

To add new tests:

1. Create new page object in `page_objects/`
2. Define locators and methods
3. Create test file (e.g., `test_dashboard.py`)
4. Import page object and write tests

Example:

```python
from page_objects.dashboard_page import DashboardPage

def test_dashboard_loads(self):
    dashboard = DashboardPage(self.driver, TestConfig.BASE_URL)
    dashboard.navigate()
    assert dashboard.is_loaded()
```

## Notes

- Email used: **Aswinchackofficial@gmail.com**
- Tests run in visible mode by default (set `HEADLESS=True` for headless)
- Implicit wait: 10 seconds
- Explicit wait: 20 seconds
- Page load timeout: 30 seconds

## Future Enhancements

- [ ] Add tests for email/password login
- [ ] Add tests for registration
- [ ] Add tests for GitHub OAuth
- [ ] Add tests for LinkedIn OAuth
- [ ] Add tests for password reset
- [ ] Add performance testing
- [ ] Add parallel test execution

