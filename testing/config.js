/**
 * Test Configuration
 */
require('dotenv').config();
const path = require('path');
const fs = require('fs');

const config = {
  // Application URLs
  baseUrl: process.env.BASE_URL || 'http://localhost:5173',
  get loginUrl() {
    return `${this.baseUrl}/login`;
  },

  // Test User Credentials
  googleEmail: 'Aswinchackofficial@gmail.com',
  googlePassword: process.env.GOOGLE_PASSWORD || '',

  // Timeouts (in milliseconds)
  implicitWait: 10000,
  explicitWait: 20000,
  pageLoadTimeout: 30000,

  // Chrome Options
  headless: process.env.HEADLESS === 'true',
  windowSize: { width: 1920, height: 1080 },

  // Screenshots
  screenshotDir: path.join(__dirname, 'screenshots'),

  // Create screenshot directory
  createScreenshotDir() {
    if (!fs.existsSync(this.screenshotDir)) {
      fs.mkdirSync(this.screenshotDir, { recursive: true });
    }
  }
};

module.exports = config;

