import asyncio
import httpx
import json

async def test_generation():
    url = "http://localhost:8006/api/v1/microlearning/generate"
    payload = {
        "title": "Python Lists",
        "context": "Introduction to Python Data Structures",
        "difficulty": "Beginner"
    }
    
    print(f"Testing generation for: {payload['title']}")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(url, json=payload)
            if response.status_code == 200:
                print("✅ Generation Successful!")
                print(json.dumps(response.json(), indent=2))
            else:
                print(f"❌ Failed: {response.status_code}")
                print(response.text)
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_generation())
