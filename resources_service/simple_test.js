const http = require('http');

function testEndpoint(path, method = 'GET', data = null) {
  return new Promise((resolve, reject) => {
    const options = {
      hostname: 'localhost',
      port: 8006,
      path: path,
      method: method,
      headers: {
        'Content-Type': 'application/json'
      }
    };

    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', (chunk) => {
        body += chunk;
      });
      res.on('end', () => {
        try {
          const jsonData = JSON.parse(body);
          resolve({ status: res.statusCode, data: jsonData });
        } catch (e) {
          resolve({ status: res.statusCode, data: body });
        }
      });
    });

    req.on('error', (err) => {
      reject(err);
    });

    if (data) {
      req.write(JSON.stringify(data));
    }
    req.end();
  });
}

async function runTests() {
  console.log('🧪 Testing Resources Service on port 8006...\n');
  
  try {
    // Test health endpoint
    console.log('1. Testing health endpoint...');
    const health = await testEndpoint('/health');
    console.log('✅ Health check:', health.status === 200 ? 'PASSED' : 'FAILED');
    console.log('   Status:', health.data.status);
    console.log('   Uptime:', health.data.uptime, 'seconds\n');
    
    // Test scraping endpoint
    console.log('2. Testing scraping endpoint...');
    const scraping = await testEndpoint('/api/scraping/resources', 'POST', {
      query: 'React tutorial',
      maxResults: 3
    });
    console.log('✅ Scraping test:', scraping.status === 200 ? 'PASSED' : 'FAILED');
    if (scraping.data.data) {
      console.log('   Resources found:', scraping.data.data.resourcesFound);
    }
    console.log('');
    
    // Test resources endpoint
    console.log('3. Testing resources endpoint...');
    const resources = await testEndpoint('/api/resources');
    console.log('✅ Resources endpoint:', resources.status === 200 ? 'PASSED' : 'FAILED');
    if (resources.data.pagination) {
      console.log('   Total resources:', resources.data.pagination.total);
    }
    console.log('');
    
    console.log('🎉 All tests completed!');
    
  } catch (error) {
    console.error('❌ Test failed:', error.message);
  }
}

runTests();
