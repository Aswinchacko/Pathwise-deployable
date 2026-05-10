# JavaScript/Node.js Selenium Tests - Quick Start

## 1. Setup (One-time)

### Install Node.js Dependencies
```bash
cd testing
npm install
```

### Configure Credentials
Edit the `.env` file:
```env
BASE_URL=http://localhost:5173
GOOGLE_PASSWORD=your_password_here
HEADLESS=false
```

## 2. Start Application
```bash
cd dashboard
npm run dev
```

Application should be running at: http://localhost:5173

## 3. Run Tests

### Option 1: Run Google Login Test
```bash
npm run test:google
```

### Option 2: Run Specific Test
```bash
npm run test:email      # Email login tests
npm run test:navigation # Navigation tests
```

### Option 3: Run All Tests
```bash
npm run test:all
# or
npm test
```

### Option 4: Windows Batch File
```bash
run_tests_windows.bat
```

### Option 5: Direct Mocha
```bash
npx mocha tests/test_google_login.js --timeout 60000
```

## Project Structure

```
testing/
├── config.js                    # Configuration
├── page_objects/
│   ├── BasePage.js             # Base page class
│   └── LoginPage.js            # Login page automation
├── tests/
│   ├── test_google_login.js    # Google OAuth tests
│   ├── test_email_login.js     # Email/password tests
│   └── test_navigation.js      # Navigation tests
├── package.json                 # Dependencies
├── .env                         # Environment variables
└── screenshots/                 # Auto-generated screenshots
```

## Available NPM Scripts

```json
{
  "test": "Run all tests",
  "test:google": "Run Google login tests",
  "test:email": "Run email login tests",
  "test:navigation": "Run navigation tests",
  "test:all": "Run all tests"
}
```

## Dependencies

- **selenium-webdriver**: Browser automation
- **chromedriver**: Chrome WebDriver
- **mocha**: Test framework
- **chai**: Assertions
- **dotenv**: Environment variables
- **mochawesome**: HTML reports (optional)

## Test Account

Email: **Aswinchackofficial@gmail.com**  
Password: Set in `.env` file

## Generate HTML Report

```bash
npm install --save-dev mochawesome
npx mocha tests/*.js --timeout 60000 --reporter mochawesome
```

Report will be in `mochawesome-report/mochawesome.html`

## Features

✓ Page Object Model (POM) pattern  
✓ Automatic screenshot capture  
✓ Explicit waits for stability  
✓ Promise-based async/await  
✓ Environment-based configuration  
✓ Multiple test runners  
✓ Comprehensive documentation  

## Debugging

### Run in visible mode (not headless)
Set in `.env`:
```env
HEADLESS=false
```

### Increase timeout
Edit test file:
```javascript
describe('My Tests', function() {
  this.timeout(120000); // 2 minutes
  // tests...
});
```

## Troubleshooting

### ChromeDriver version mismatch
```bash
npm install chromedriver@latest
```

### Tests timing out
- Increase timeout in test or config
- Check if application is running
- Run in non-headless mode to see what's happening

### Screenshots not saving
Check that `screenshots/` directory has write permissions

## Example Test

```javascript
it('should login with Google', async function() {
  await loginPage.navigate();
  await loginPage.loginWithGoogle(
    config.googleEmail,
    config.googlePassword
  );
  
  const isSuccess = await loginPage.isLoginSuccessful();
  expect(isSuccess).to.be.true;
});
```

## Next Steps

- Add more page objects (Dashboard, Settings, etc.)
- Add more test cases
- Set up CI/CD integration
- Add parallel test execution
- Add performance testing

## Notes

- Default timeout: 60 seconds per test
- Screenshots saved with timestamps
- Tests run in Chrome by default
- Can be extended for Firefox, Edge, Safari

