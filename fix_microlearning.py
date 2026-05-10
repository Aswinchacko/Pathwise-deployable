import httpx
import asyncio
import json

ROADMAP_ID = "roadmap_20260203_114431_3086"
ROADMAP_API_URL = "http://localhost:8000"
MICROLEARNING_API_URL = "http://localhost:8006"

async def fix_roadmap():
    async with httpx.AsyncClient() as client:
        # 1. Fetch roadmap from roadmap_api
        # We don't have a direct endpoint for get_by_id in the exposed API list I saw earlier (it was get_user_roadmaps or get_all)
        # But we can try to find it in "all" or maybe there is a get by ID I missed?
        # Re-checking main.py of roadmap_api:
        # It has /api/roadmap/roadmaps/{roadmap_id} DELETE, but NO GET by ID?
        # Wait, let's check roadmap_api/main.py again.
        
        # It has:
        # @app.post("/api/roadmap/generate-roadmap")
        # @app.get("/api/roadmap/roadmaps/domains")
        # @app.get("/api/roadmap/roadmaps/similar")
        # @app.get("/api/roadmap/roadmaps/recommendations")
        # @app.get("/api/roadmap/roadmaps/user/{user_id}")
        # @app.get("/api/roadmap/roadmaps/all")
        # @app.get("/api/roadmap/resources/domain/{domain}")
        # @app.get("/api/roadmap/resources/skills")
        # @app.delete("/api/roadmap/roadmaps/{roadmap_id}")
        
        # It seems there is NO endpoint to get a single roadmap by ID in roadmap_api! Make sense?
        # But /api/roadmap/roadmaps/all returns a list. We can filter there.
        
        print(f"Fetching latest roadmaps from {ROADMAP_API_URL}...")
        try:
            resp = await client.get(f"{ROADMAP_API_URL}/api/roadmap/roadmaps/all", params={"limit": 100})
            resp.raise_for_status()
            data = resp.json()
            roadmaps = data.get("roadmaps", [])
            
            target_roadmap = next((r for r in roadmaps if r["id"] == ROADMAP_ID), None)
            
            if not target_roadmap:
                print(f"Roadmap {ROADMAP_ID} not found in roadmap_api.")
                return
            
            print(f"Found roadmap: {target_roadmap['title']}")
            
            # 2. Construct milestones payload
            # content.py/initialize_roadmap_structure expects:
            # roadmap_id: str
            # milestones: List[dict]
            #   each milestone: { "id": str, "title": str, "topics": List[str] }
            
            # roadmap_api/main.py logic:
            # milestones.append({
            #     "id": f"m_{i}",
            #     "title": step["category"],
            #     "topics": step["skills"]
            # })
            
            steps = target_roadmap.get("steps", [])
            milestones_payload = []
            for i, step in enumerate(steps):
                milestones_payload.append({
                    "id": f"m_{i}",
                    "title": step.get("category", "Unknown"),
                    "topics": step.get("skills", [])
                })
            
            # 3. Call initialize-structure
            init_url = f"{MICROLEARNING_API_URL}/api/v1/microlearning/initialize-structure"
            print(f"Initializing structure at {init_url}...")
            
            init_resp = await client.post(
                init_url, 
                params={"roadmap_id": ROADMAP_ID},
                json=milestones_payload
            )
            
            if init_resp.status_code == 200:
                print("Success! Microlearning structure initialized.")
                print(init_resp.json())
            else:
                print(f"Failed to initialize. Status: {init_resp.status_code}")
                print(init_resp.text)
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(fix_roadmap())
