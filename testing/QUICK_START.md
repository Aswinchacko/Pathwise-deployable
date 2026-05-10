# Quick Start - Selenium Testing

## 1. Setup (One-time)

### Install Dependencies
```bash
cd testing
pip install -r requirements.txt
```

### Configure Credentials
Create a `.env` file:
```env
BASE_URL=http://localhost:5173
GOOGLE_PASSWORD=your_password_here
HEADLESS=False
```

## 2. Start Application
```bash
cd dashboard
npm run dev
```

Application should be running at: http://localhost:5173

## 3. Run Tests

### Option 1: Run Specific Test (Google Login)
```bash
cd testing
python test_google_login.py
```

### Option 2: Run All Tests
```bash
cd testing
run_all_tests.bat
```

### Option 3: Run with Pytest
```bash
pytest test_google_login.py -v -s
pytest test_email_login.py -v -s
pytest test_navigation.py -v -s
```

## Test Files

- **test_google_login.py** - Google OAuth login tests
- **test_email_login.py** - Email/password login tests
- **test_navigation.py** - Navigation and link tests

## Screenshots

All screenshots are automatically saved to `testing/screenshots/` with timestamps.

## Test Account

Email: **Aswinchackofficial@gmail.com**  
Password: Set in `.env` file

## Troubleshooting

### Chrome not found
```bash
pip install --upgrade webdriver-manager
```

### Tests failing
1. Ensure application is running (npm run dev)
2. Check BASE_URL in .env matches your app
3. For Google login, ensure GOOGLE_PASSWORD is set

### Need help?
Check the detailed README.md in the testing folder.

