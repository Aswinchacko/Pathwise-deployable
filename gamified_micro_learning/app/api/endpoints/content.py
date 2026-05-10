from fastapi import APIRouter, HTTPException, BackgroundTasks, Body
from typing import List, Optional
from app.models.content import RoadmapStructure, MilestoneContent, MicroTopic
from app.models.user import UserProgress
from app.services.ai_generator import ai_service
from app.db.mongodb import settings

router = APIRouter()

@router.post("/generate", response_model=MicroTopic)
async def generate_micro_learning_content(
    title: str = Body(..., embed=True),
    context: str = Body(..., embed=True),
    difficulty: str = Body("Beginner", embed=True),
    roadmap_id: Optional[str] = Body(None, embed=True),
    milestone_id: Optional[str] = Body(None, embed=True),
    topic_id: Optional[str] = Body(None, embed=True)
):
    """
    Generate AI content for a specific topic.
    If roadmap_id, milestone_id, and topic_id are provided, it updates the existing record.
    """
    content = await ai_service.generate_micro_topic(title, context, difficulty)
    if not content.short_explanation:
         raise HTTPException(status_code=500, detail="Failed to generate content")
    
    # If context info is provided, update the database
    if roadmap_id and milestone_id and topic_id:
        structure = await RoadmapStructure.find_one(RoadmapStructure.roadmap_id == roadmap_id)
        if structure:
            milestone = next((m for m in structure.milestones if m.milestone_id == milestone_id), None)
            if milestone:
                for i, t in enumerate(milestone.topics):
                    if t.topic_id == topic_id:
                        # Preserve ID but update content
                        content.topic_id = topic_id
                        milestone.topics[i] = content
                        await structure.save()
                        break
    
    return content

@router.get("/{roadmap_id}", response_model=RoadmapStructure)
async def get_roadmap_structure(roadmap_id: str):
    """
    Get the full structure (milestones and topics) for a roadmap.
    """
    structure = await RoadmapStructure.find_one(RoadmapStructure.roadmap_id == roadmap_id)
    if not structure:
        raise HTTPException(status_code=404, detail="Roadmap structure not found")
    return structure

@router.get("/{roadmap_id}/{milestone_id}", response_model=List[MicroTopic])
async def get_milestone_content(roadmap_id: str, milestone_id: str):
    """
    Get all micro-topics for a specific milestone.
    """
    structure = await RoadmapStructure.find_one(RoadmapStructure.roadmap_id == roadmap_id)
    if not structure:
        raise HTTPException(status_code=404, detail="Roadmap structure not found")
        
    milestone = next((m for m in structure.milestones if m.milestone_id == milestone_id), None)
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
        
    return milestone.topics

@router.post("/initialize-structure")
async def initialize_roadmap_structure(roadmap_id: str, milestones: List[dict]):
    """
    Internal endpoint to initialize the empty structure for a roadmap.
    This would be called by the main Roadmap Service when a user generates a roadmap.
    """
    existing = await RoadmapStructure.find_one(RoadmapStructure.roadmap_id == roadmap_id)
    if existing:
        return {"message": "Structure already exists"}
        
    # Convert dicts content to Models
    milestone_objs = []
    for m in milestones:
        # Create skeletons for topics
        topics = []
        for t_title in m.get("topics", []): 
            # Temporary placeholder until AI generates it
            topics.append(MicroTopic(
                topic_id=f"t_{abs(hash(t_title))}",
                title=t_title, 
                short_explanation="",
                key_points=[]
            ))
            
        milestone_objs.append(MilestoneContent(
            milestone_id=str(m.get("id")),
            title=m.get("title", "Milestone"),
            topics=topics
        ))
        
    structure = RoadmapStructure(
        roadmap_id=roadmap_id,
        milestones=milestone_objs
    )
    await structure.insert()
    return {"status": "created", "roadmap_id": roadmap_id}
