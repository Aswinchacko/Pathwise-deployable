// Test script to debug authentication issues
const axios = require('axios')

const API_BASE_URL = 'http://localhost:5000/api'

async function testAuth() {
  try {
    console.log('Testing authentication flow...')
    
    // Test 1: Check if server is running
    console.log('\n1. Testing server health...')
    const healthResponse = await axios.get(`${API_BASE_URL}/health`)
    console.log('✅ Server is running:', healthResponse.data)
    
    // Test 2: Try to login with test credentials
    console.log('\n2. Testing login...')
    const loginResponse = await axios.post(`${API_BASE_URL}/auth/login`, {
      email: 'admin@pathwise.com',
      password: 'admin123'
    })
    console.log('✅ Login successful:', loginResponse.data.message)
    
    const token = loginResponse.data.token
    console.log('Token received:', token ? 'Yes' : 'No')
    
    // Test 3: Test auth middleware with test endpoint
    console.log('\n3. Testing auth middleware...')
    const authTestResponse = await axios.get(`${API_BASE_URL}/test-auth`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    console.log('✅ Auth middleware working:', authTestResponse.data)
    
    // Test 4: Test profile update
    console.log('\n4. Testing profile update...')
    const profileUpdateResponse = await axios.put(`${API_BASE_URL}/auth/profile`, {
      firstName: 'Admin',
      lastName: 'User',
      full_name: 'Admin User',
      summary: 'Test profile update'
    }, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    console.log('✅ Profile update successful:', profileUpdateResponse.data.message)
    
  } catch (error) {
    console.error('❌ Test failed:', error.response?.data || error.message)
    if (error.response?.status === 401) {
      console.error('401 Unauthorized - Check token and auth middleware')
    }
  }
}

testAuth()
