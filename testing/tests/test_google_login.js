/**
 * Google OAuth Login Tests
 */
const { Builder } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');
const { expect } = require('chai');
const config = require('../config');
const LoginPage = require('../page_objects/LoginPage');

describe('Google OAuth Login Tests', function() {
  let driver;
  let loginPage;

  // Setup - runs before each test
  beforeEach(async function() {
    console.log('\n' + '='.repeat(50));
    console.log('Setting up Chrome WebDriver...');
    console.log('='.repeat(50));

    // Create screenshot directory
    config.createScreenshotDir();

    // Chrome options
    const options = new chrome.Options();
    if (config.headless) {
      options.addArguments('--headless');
    }
    options.addArguments(`--window-size=${config.windowSize.width},${config.windowSize.height}`);
    options.addArguments('--disable-blink-features=AutomationControlled');
    options.addArguments('--no-sandbox');
    options.addArguments('--disable-dev-shm-usage');

    // Initialize driver
    driver = await new Builder()
      .forBrowser('chrome')
      .setChromeOptions(options)
      .build();

    // Set timeouts
    await driver.manage().setTimeouts({
      implicit: config.implicitWait,
      pageLoad: config.pageLoadTimeout
    });

    // Initialize page object
    loginPage = new LoginPage(driver, config.baseUrl);
  });

  // Teardown - runs after each test
  afterEach(async function() {
    console.log('\n' + '='.repeat(50));
    console.log('Tearing down WebDriver...');
    console.log('='.repeat(50));

    await new Promise(resolve => setTimeout(resolve, 2000)); // Brief pause
    if (driver) {
      await driver.quit();
    }
  });

  it('should navigate to login page', async function() {
    console.log('\n[TEST] Navigating to login page...');

    await loginPage.navigate();

    // Verify we're on the login page
    const currentUrl = await driver.getCurrentUrl();
    expect(currentUrl).to.include('/login');

    const pageSource = await driver.getPageSource();
    expect(pageSource).to.include('Welcome Back');

    console.log('[PASS] Successfully navigated to login page');
  });

  it('should have Google Sign-In button present', async function() {
    console.log('\n[TEST] Checking Google Sign-In button...');

    await loginPage.navigate();

    // Check if Google button container exists
    const isVisible = await loginPage.isElementVisible(
      loginPage.locators.googleSigninButton,
      10000
    );
    expect(isVisible).to.be.true;

    console.log('[PASS] Google Sign-In button is present');
  });

  it('should complete Google OAuth login flow', async function() {
    console.log('\n[TEST] Testing complete Google OAuth login...');

    if (!config.googlePassword) {
      console.log('[SKIP] GOOGLE_PASSWORD not set in environment variables');
      this.skip();
    }

    // Navigate to login page
    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Perform Google login
    try {
      await loginPage.loginWithGoogle(
        config.googleEmail,
        config.googlePassword
      );

      // Wait for redirect
      await new Promise(resolve => setTimeout(resolve, 5000));

      // Verify login success
      const isSuccess = await loginPage.isLoginSuccessful();
      expect(isSuccess).to.be.true;

      console.log('[PASS] Google OAuth login successful!');

    } catch (error) {
      console.error(`[FAIL] Google login failed: ${error.message}`);
      await loginPage.takeScreenshot('final_error');
      throw error;
    }
  });

  it('should complete Google login with detailed screenshots', async function() {
    console.log('\n[TEST] Google login with step-by-step screenshots...');

    if (!config.googlePassword) {
      console.log('[SKIP] GOOGLE_PASSWORD not set in environment variables');
      this.skip();
    }

    try {
      // Step 1: Navigate
      console.log('Step 1: Navigating to login page...');
      await loginPage.navigate();
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Step 2: Click Google button
      console.log('Step 2: Clicking Google Sign-In button...');
      await loginPage.clickGoogleSignin();
      await new Promise(resolve => setTimeout(resolve, 3000));

      // Step 3: Handle OAuth
      console.log('Step 3: Handling Google OAuth...');
      await loginPage.handleGoogleOAuth(
        config.googleEmail,
        config.googlePassword
      );

      // Step 4: Verify success
      console.log('Step 4: Verifying login success...');
      await new Promise(resolve => setTimeout(resolve, 5000));
      await loginPage.takeScreenshot('final_success');

      const currentUrl = await loginPage.getCurrentUrl();
      console.log(`Final URL: ${currentUrl}`);

      const isSuccess = await loginPage.isLoginSuccessful();
      expect(isSuccess).to.be.true;

      console.log('[PASS] Google OAuth login completed successfully!');

    } catch (error) {
      console.error(`[FAIL] Test failed: ${error.message}`);
      await loginPage.takeScreenshot('test_failure');
      throw error;
    }
  });
});

