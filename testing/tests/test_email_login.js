/**
 * Email/Password Login Tests
 */
const { Builder } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');
const { expect } = require('chai');
const config = require('../config');
const LoginPage = require('../page_objects/LoginPage');

describe('Email/Password Login Tests', function() {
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

  it('should have all login page elements present', async function() {
    console.log('\n[TEST] Checking login page elements...');

    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Check email input
    let isVisible = await loginPage.isElementVisible(loginPage.locators.emailInput);
    expect(isVisible).to.be.true;

    // Check password input
    isVisible = await loginPage.isElementVisible(loginPage.locators.passwordInput);
    expect(isVisible).to.be.true;

    // Check submit button
    isVisible = await loginPage.isElementVisible(loginPage.locators.submitButton);
    expect(isVisible).to.be.true;

    // Check Google button
    isVisible = await loginPage.isElementVisible(loginPage.locators.googleSigninButton);
    expect(isVisible).to.be.true;

    console.log('[PASS] All login page elements are present');
  });

  it('should show validation for empty fields', async function() {
    console.log('\n[TEST] Testing empty field validation...');

    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Try to submit empty form
    await loginPage.click(loginPage.locators.submitButton);
    await new Promise(resolve => setTimeout(resolve, 2000));

    await loginPage.takeScreenshot('empty_fields_validation');

    // Should still be on login page
    const currentUrl = await driver.getCurrentUrl();
    expect(currentUrl).to.include('/login');

    console.log('[PASS] Form validation working for empty fields');
  });

  it('should handle invalid email format', async function() {
    console.log('\n[TEST] Testing invalid email format...');

    await loginPage.navigate();
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Enter invalid email
    await loginPage.inputText(loginPage.locators.emailInput, 'invalid-email');
    await loginPage.inputText(loginPage.locators.passwordInput, 'password123');

    await loginPage.takeScreenshot('invalid_email_format');
    await loginPage.click(loginPage.locators.submitButton);
    await new Promise(resolve => setTimeout(resolve, 2000));

    // Should show error or validation
    const currentUrl = await driver.getCurrentUrl();
    expect(currentUrl).to.include('/login');

    console.log('[PASS] Invalid email format handled correctly');
  });
});

