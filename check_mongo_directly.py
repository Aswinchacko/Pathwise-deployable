import asyncio
from pymongo import MongoClient
import httpx

ROADMAP_ID = "roadmap_20260203_114431_3086"
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "pathwise"
MICROLEARNING_API_URL = "http://localhost:8006"

async def fix_via_mongo():
    try:
        client = MongoClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        collection = db["roadmap"]
        
        print(f"Connected to MongoDB: {DATABASE_NAME}")
        
        doc = collection.find_one({"roadmap_id": ROADMAP_ID})
        
        if not doc:
            print(f"Roadmap {ROADMAP_ID} NOT found in MongoDB.")
            print("Recent roadmaps:")
            for r in collection.find().sort("created_at", -1).limit(5):
                print(f"- {r.get('roadmap_id')} ({r.get('title')}) - {r.get('created_at')}")
            return

        print(f"Found roadmap: {doc.get('title')}")
        
        # Prepare milestones
        steps = doc.get("steps", [])
        milestones_payload = []
        for i, step in enumerate(steps):
            milestones_payload.append({
                "id": f"m_{i}",
                "title": step.get("category", "Unknown"),
                "topics": step.get("skills", [])
            })
            
        print(f"Prepared {len(milestones_payload)} milestones.")
        
        # Call microlearning init
        async with httpx.AsyncClient() as http_client:
            init_url = f"{MICROLEARNING_API_URL}/api/v1/microlearning/initialize-structure"
            print(f"Initializing structure at {init_url}...")
            
            resp = await http_client.post(
                init_url, 
                params={"roadmap_id": ROADMAP_ID},
                json=milestones_payload
            )
            
            if resp.status_code == 200:
                print("Success! Microlearning structure initialized.")
            else:
                print(f"Failed to initialize. Status: {resp.status_code}")
                print(resp.text)
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(fix_via_mongo())
