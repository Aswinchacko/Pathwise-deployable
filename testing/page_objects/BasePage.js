/**
 * Base Page Object
 */
const { By, until } = require('selenium-webdriver');
const fs = require('fs');
const path = require('path');

class BasePage {
  constructor(driver, timeout = 20000) {
    this.driver = driver;
    this.timeout = timeout;
  }

  /**
   * Find element with explicit wait
   */
  async findElement(locator) {
    try {
      return await this.driver.wait(
        until.elementLocated(locator),
        this.timeout
      );
    } catch (error) {
      throw new Error(`Element not found: ${locator}`);
    }
  }

  /**
   * Find clickable element with explicit wait
   */
  async findClickableElement(locator) {
    try {
      const element = await this.findElement(locator);
      return await this.driver.wait(
        until.elementIsVisible(element),
        this.timeout
      );
    } catch (error) {
      throw new Error(`Element not clickable: ${locator}`);
    }
  }

  /**
   * Click element
   */
  async click(locator) {
    const element = await this.findClickableElement(locator);
    await element.click();
  }

  /**
   * Input text into element
   */
  async inputText(locator, text) {
    const element = await this.findElement(locator);
    await element.clear();
    await element.sendKeys(text);
  }

  /**
   * Get text from element
   */
  async getText(locator) {
    const element = await this.findElement(locator);
    return await element.getText();
  }

  /**
   * Check if element is visible
   */
  async isElementVisible(locator, timeout = 5000) {
    try {
      const element = await this.driver.wait(
        until.elementLocated(locator),
        timeout
      );
      return await element.isDisplayed();
    } catch (error) {
      return false;
    }
  }

  /**
   * Wait for URL to contain text
   */
  async waitForUrlContains(text, timeout = null) {
    timeout = timeout || this.timeout;
    await this.driver.wait(until.urlContains(text), timeout);
  }

  /**
   * Take screenshot
   */
  async takeScreenshot(name) {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const screenshotPath = path.join(
      __dirname,
      '..',
      'screenshots',
      `${name}_${timestamp}.png`
    );

    // Ensure directory exists
    const dir = path.dirname(screenshotPath);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }

    const screenshot = await this.driver.takeScreenshot();
    fs.writeFileSync(screenshotPath, screenshot, 'base64');
    console.log(`Screenshot saved: ${screenshotPath}`);
    return screenshotPath;
  }

  /**
   * Switch to window by index (default: last window)
   */
  async switchToWindow(windowIndex = -1) {
    const handles = await this.driver.getAllWindowHandles();
    const index = windowIndex < 0 ? handles.length + windowIndex : windowIndex;
    await this.driver.switchTo().window(handles[index]);
  }

  /**
   * Get current URL
   */
  async getCurrentUrl() {
    return await this.driver.getCurrentUrl();
  }

  /**
   * Sleep for specified milliseconds
   */
  async sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

module.exports = BasePage;

