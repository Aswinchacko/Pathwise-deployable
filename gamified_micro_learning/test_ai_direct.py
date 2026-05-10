import asyncio
import logging
from app.services.ai_generator import ai_service

# Configure logging to see errors
logging.basicConfig(level=logging.INFO)

async def test_direct_generation():
    print("Testing AI Service directly...")
    try:
        content = await ai_service.generate_micro_topic(
            title="Understanding Python Asyncio", 
            context="Advanced Python Concurrency",
            difficulty="Advanced"
        )
        print("\n✅ Service Returned:")
        print(f"ID: {content.topic_id}")
        print(f"Title: {content.title}")
        print(f"Explanation Preview: {content.short_explanation[:200]}...")
        
        if content.topic_id.startswith("mock") or content.topic_id.startswith("sim"):
             print("⚠️  WARNING: Returned MOCK content.")
        else:
             print("🎉 Success: Real AI content generated.")
             
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_direct_generation())
