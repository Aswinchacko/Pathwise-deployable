import asyncio
import httpx
import sys

async def test_health():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("http://localhost:8006/health")
            if response.status_code == 200:
                print("✅ Service Health Check Passed!")
                return True
            else:
                print(f"❌ Service returned status {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Failed to connect: {e}")
            return False

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test_health())
