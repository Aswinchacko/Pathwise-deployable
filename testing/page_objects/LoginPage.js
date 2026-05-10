/**
 * Login Page Object
 */
const { By, until } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class LoginPage extends BasePage {
  constructor(driver, baseUrl) {
    super(driver);
    this.baseUrl = baseUrl;
    this.url = `${baseUrl}/login`;

    // Locators
    this.locators = {
      emailInput: By.id('email'),
      passwordInput: By.id('password'),
      rememberMeCheckbox: By.name('rememberMe'),
      submitButton: By.css('button[type="submit"]'),
      googleSigninButton: By.id('google-signin-button'),
      githubButton: By.css('.social-btn.github'),
      linkedinButton: By.css('.social-btn.linkedin'),
      errorMessage: By.css('.error-message'),
      successMessage: By.css('.success-message'),
      forgotPasswordLink: By.css('a[href="/forgot-password"]'),
      signupLink: By.css('a[href="/register"]'),

      // Google OAuth
      googleEmailInput: By.id('identifierId'),
      googleNextButton: By.id('identifierNext'),
      googlePasswordInput: By.name('Passwd'),
      googlePasswordNext: By.id('passwordNext')
    };
  }

  /**
   * Navigate to login page
   */
  async navigate() {
    await this.driver.get(this.url);
    console.log(`Navigated to: ${this.url}`);
    await this.takeScreenshot('01_login_page');
  }

  /**
   * Login using email and password
   */
  async loginWithEmail(email, password, rememberMe = false) {
    await this.inputText(this.locators.emailInput, email);
    await this.inputText(this.locators.passwordInput, password);

    if (rememberMe) {
      await this.click(this.locators.rememberMeCheckbox);
    }

    await this.takeScreenshot('02_before_submit');
    await this.click(this.locators.submitButton);
    console.log('Login form submitted');
  }

  /**
   * Click Google Sign-In button
   */
  async clickGoogleSignin() {
    console.log('Waiting for Google Sign-In button...');
    await this.sleep(2000); // Wait for Google button to render

    // The Google button is rendered inside a div with id="google-signin-button"
    const googleContainer = await this.findElement(this.locators.googleSigninButton);
    await this.takeScreenshot('03_google_button_found');

    try {
      // Google renders an iframe inside the container
      const iframe = await googleContainer.findElement(By.tagName('iframe'));
      await this.driver.switchTo().frame(iframe);

      // Click the actual Google sign-in button inside the iframe
      const googleBtn = await this.driver.wait(
        until.elementLocated(By.css('div[role="button"]')),
        this.timeout
      );
      await this.takeScreenshot('04_before_google_click');
      await googleBtn.click();
      console.log('Clicked Google Sign-In button');

      // Switch back to main content
      await this.driver.switchTo().defaultContent();
    } catch (error) {
      console.log(`Error clicking Google button: ${error.message}`);
      // Try alternative method - click the container itself
      await this.driver.executeScript('arguments[0].click();', googleContainer);
      console.log('Clicked Google container using JavaScript');
    }
  }

  /**
   * Handle Google OAuth popup/redirect
   */
  async handleGoogleOAuth(email, password) {
    console.log('Handling Google OAuth...');

    // Wait for Google login page to load
    await this.sleep(3000);

    // Switch to Google OAuth window if it's a popup
    const handles = await this.driver.getAllWindowHandles();
    if (handles.length > 1) {
      await this.switchToWindow(-1);
      console.log('Switched to Google OAuth popup');
    }

    await this.takeScreenshot('05_google_oauth_page');

    try {
      // Enter email
      console.log(`Entering email: ${email}`);
      const emailInput = await this.driver.wait(
        until.elementLocated(this.locators.googleEmailInput),
        this.timeout
      );
      await emailInput.clear();
      await emailInput.sendKeys(email);
      await this.takeScreenshot('06_email_entered');

      // Click Next
      const nextButton = await this.findClickableElement(this.locators.googleNextButton);
      await nextButton.click();
      console.log('Clicked Next after email');
      await this.sleep(2000);

      await this.takeScreenshot('07_password_page');

      // Enter password
      console.log('Entering password...');
      const passwordInput = await this.driver.wait(
        until.elementLocated(this.locators.googlePasswordInput),
        this.timeout
      );
      await passwordInput.clear();
      await passwordInput.sendKeys(password);
      await this.takeScreenshot('08_password_entered');

      // Click Next
      const passwordNext = await this.findClickableElement(this.locators.googlePasswordNext);
      await passwordNext.click();
      console.log('Clicked Next after password');

      // Wait for redirect back to app
      await this.sleep(5000);
      await this.takeScreenshot('09_after_google_login');

    } catch (error) {
      console.error(`Error during Google OAuth: ${error.message}`);
      await this.takeScreenshot('error_google_oauth');
      throw error;
    }
  }

  /**
   * Complete Google OAuth login flow
   */
  async loginWithGoogle(email, password) {
    await this.clickGoogleSignin();
    await this.handleGoogleOAuth(email, password);

    // Switch back to main window if needed
    const handles = await this.driver.getAllWindowHandles();
    if (handles.length > 1) {
      await this.driver.switchTo().window(handles[0]);
    }

    // Wait for successful login redirect
    console.log('Waiting for login success...');
    await this.sleep(3000);
    await this.takeScreenshot('10_login_complete');
  }

  /**
   * Check if login was successful
   */
  async isLoginSuccessful() {
    const currentUrl = await this.getCurrentUrl();
    return currentUrl.includes('/dashboard') || currentUrl.includes('/admin');
  }

  /**
   * Get error message if present
   */
  async getErrorMessage() {
    const visible = await this.isElementVisible(this.locators.errorMessage, 2000);
    if (visible) {
      return await this.getText(this.locators.errorMessage);
    }
    return null;
  }

  /**
   * Click GitHub login button
   */
  async clickGithubLogin() {
    await this.click(this.locators.githubButton);
  }

  /**
   * Click LinkedIn login button
   */
  async clickLinkedinLogin() {
    await this.click(this.locators.linkedinButton);
  }
}

module.exports = LoginPage;

