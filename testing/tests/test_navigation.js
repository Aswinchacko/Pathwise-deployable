/**
 * Navigation Tests
 */
const { Builder } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');
const { expect } = require('chai');
const config = require('../config');
const LoginPage = require('../page_objects/LoginPage');

describe('Navigation Tests', function() {
  let driver;
  let loginPage;

  beforeEach(async function() {
    console.log('\n' + '='.repeat(50));
    console.log('Setting up Chrome WebDriver...');
    console.log('='.repeat(50));

    config.createScreenshotDir();

    const options = new chrome.Options();
    if (config.headless) {
      options.addArguments('--headless');
    }
    options.addArguments(`--window-size=${config.windowSize.width},${config.windowSize.height}`);
    options.addArguments('--no-sandbox');
    options.addArguments('--disable-dev-shm-usage');

    driver = await new Builder()
      .forBrowser('chrome')
      .setChromeOptions(options)
      .build();

    await driver.manage().setTimeouts({
      implicit: config.implicitWait,
      pageLoad: config.pageLoadTimeout
    });

    loginPage = new LoginPage(driver, config.baseUrl);
  });

  afterEach(async function() {
    console.log('\n' + '='.repeat(50));
    console.log('Tearing down WebDriver...');
    console.log('='.repeat(50));

    await new Promise(resolve => setTimeout(resolve, 2000));
    if (driver) {
      await driver.quit();
    }
  });

  it('should navigate to login page', async function() {
    console.log('\n[TEST] Navigating to login page...');

    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Verify URL
    const currentUrl = await driver.getCurrentUrl();
    expect(currentUrl).to.include('/login');

    // Verify page content
    const pageSource = await driver.getPageSource();
    expect(pageSource).to.include('Welcome Back');

    await loginPage.takeScreenshot('login_page_loaded');
    console.log('[PASS] Successfully navigated to login page');
  });

  it('should navigate to register page from login', async function() {
    console.log('\n[TEST] Navigating to register page...');

    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Click sign up link
    await loginPage.click(loginPage.locators.signupLink);
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Verify we're on register page
    const currentUrl = await driver.getCurrentUrl();
    expect(currentUrl).to.include('/register');

    await loginPage.takeScreenshot('register_page');
    console.log('[PASS] Successfully navigated to register page');
  });

  it('should navigate to forgot password page', async function() {
    console.log('\n[TEST] Testing forgot password link...');

    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Click forgot password
    await loginPage.click(loginPage.locators.forgotPasswordLink);
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Verify navigation
    const currentUrl = await driver.getCurrentUrl();
    expect(currentUrl).to.include('/forgot-password');

    await loginPage.takeScreenshot('forgot_password_page');
    console.log('[PASS] Forgot password link works correctly');
  });
});

