const axios = require('axios');

async function testResourcesService() {
  const baseURL = 'http://localhost:8006';
  
  try {
    console.log('🧪 Testing Resources Service on port 8006...\n');
    
    // Test health endpoint
    console.log('1. Testing health endpoint...');
    const healthResponse = await axios.get(`${baseURL}/health`);
    console.log('✅ Health check passed:', healthResponse.data.status);
    console.log('   Uptime:', healthResponse.data.uptime, 'seconds\n');
    
    // Test scraping endpoint
    console.log('2. Testing scraping endpoint...');
    const scrapingResponse = await axios.post(`${baseURL}/api/scraping/resources`, {
      query: 'React tutorial',
      maxResults: 3
    });
    console.log('✅ Scraping test passed');
    console.log('   Resources found:', scrapingResponse.data.data.resourcesFound);
    console.log('   Sample resource:', scrapingResponse.data.data.resources[0]?.title || 'None');
    console.log('');
    
    // Test resources endpoint
    console.log('3. Testing resources endpoint...');
    const resourcesResponse = await axios.get(`${baseURL}/api/resources`);
    console.log('✅ Resources endpoint passed');
    console.log('   Total resources:', resourcesResponse.data.pagination?.total || 0);
    console.log('');
    
    // Test search endpoint
    console.log('4. Testing search endpoint...');
    const searchResponse = await axios.get(`${baseURL}/api/resources/search?q=React`);
    console.log('✅ Search endpoint passed');
    console.log('   Search results:', searchResponse.data.resultsCount || 0);
    console.log('');
    
    console.log('🎉 All tests passed! Resources Service is working correctly on port 8006.');
    
  } catch (error) {
    console.error('❌ Test failed:', error.message);
    if (error.response) {
      console.error('   Status:', error.response.status);
      console.error('   Data:', error.response.data);
    }
  }
}

testResourcesService();
