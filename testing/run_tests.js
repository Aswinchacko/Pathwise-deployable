/**
 * Quick test runner for Google login
 */
const { spawn } = require('child_process');

console.log('='.repeat(60));
console.log('PathWise - Running Google Login Tests');
console.log('='.repeat(60));
console.log();

const mocha = spawn('npx', ['mocha', 'tests/test_google_login.js', '--timeout', '60000'], {
  stdio: 'inherit',
  shell: true
});

mocha.on('close', (code) => {
  console.log();
  console.log('='.repeat(60));
  if (code === 0) {
    console.log('✓ Tests completed successfully!');
  } else {
    console.log('✗ Tests failed');
  }
  console.log('='.repeat(60));
  process.exit(code);
});

