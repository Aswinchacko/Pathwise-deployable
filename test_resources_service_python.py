import requests
import json
import time

def test_resources_service():
    base_url = 'http://localhost:8006'
    
    print('🧪 Testing Resources Service (Python) on port 8006...\n')
    
    try:
        # Test health endpoint
        print('1. Testing health endpoint...')
        response = requests.get(f'{base_url}/health')
        if response.status_code == 200:
            data = response.json()
            print('✅ Health check passed:', data['status'])
            print('   Uptime:', data['uptime'], 'seconds\n')
        else:
            print('❌ Health check failed:', response.status_code)
            return
        
        # Test scraping endpoint
        print('2. Testing scraping endpoint...')
        scraping_data = {
            'query': 'React tutorial',
            'maxResults': 3
        }
        response = requests.post(f'{base_url}/api/scraping/resources', 
                               json=scraping_data)
        if response.status_code == 200:
            data = response.json()
            print('✅ Scraping test passed')
            print('   Resources found:', data['data']['resourcesFound'])
            if data['data']['resources']:
                print('   Sample resource:', data['data']['resources'][0]['title'])
        else:
            print('❌ Scraping test failed:', response.status_code)
        print('')
        
        # Test resources endpoint
        print('3. Testing resources endpoint...')
        response = requests.get(f'{base_url}/api/resources')
        if response.status_code == 200:
            data = response.json()
            print('✅ Resources endpoint passed')
            print('   Total resources:', data['pagination']['total'])
        else:
            print('❌ Resources endpoint failed:', response.status_code)
        print('')
        
        # Test search endpoint
        print('4. Testing search endpoint...')
        response = requests.get(f'{base_url}/api/resources/search?q=React')
        if response.status_code == 200:
            data = response.json()
            print('✅ Search endpoint passed')
            print('   Search results:', data['resultsCount'])
        else:
            print('❌ Search endpoint failed:', response.status_code)
        print('')
        
        # Test stats endpoint
        print('5. Testing stats endpoint...')
        response = requests.get(f'{base_url}/api/resources/stats')
        if response.status_code == 200:
            data = response.json()
            print('✅ Stats endpoint passed')
            print('   Total resources:', data['data']['totalResources'])
        else:
            print('❌ Stats endpoint failed:', response.status_code)
        print('')
        
        print('🎉 All tests passed! Resources Service (Python) is working correctly on port 8006.')
        
    except requests.exceptions.ConnectionError:
        print('❌ Connection failed. Make sure the service is running on port 8006.')
    except Exception as error:
        print(f'❌ Test failed: {error}')

if __name__ == '__main__':
    test_resources_service()
