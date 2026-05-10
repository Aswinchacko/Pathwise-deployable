from fastapi import APIRouter, HTTPException, Depends
from typing import List
from datetime import datetime
from app.models.user import UserProgress, TopicStatus, DailyStreak
from app.models.content import RoadmapStructure
from app.services.gamification import gamification_service

router = APIRouter()

@router.get("/progress/{user_id}/{roadmap_id}", response_model=UserProgress)
async def get_user_progress(user_id: str, roadmap_id: str):
    """
    Get progress for a specific user on a specific roadmap.
    Creates a new progress record if one doesn't exist.
    """
    progress = await UserProgress.find_one(
        UserProgress.user_id == user_id,
        UserProgress.roadmap_id == roadmap_id
    )
    
    if not progress:
        # Initialize new progress
        # We need the structure to unlock the first topic
        structure = await RoadmapStructure.find_one(RoadmapStructure.roadmap_id == roadmap_id)
        if not structure:
             raise HTTPException(status_code=404, detail="Roadmap structure not found, cannot initialize progress.")
             
        progress = UserProgress(user_id=user_id, roadmap_id=roadmap_id)
        
        # Unlock first topic of first milestone
        if structure.milestones and structure.milestones[0].topics:
            first_topic = structure.milestones[0].topics[0]
            progress.topic_states[first_topic.topic_id] = TopicStatus(topic_id=first_topic.topic_id, status="unlocked")
            progress.unlocked_topic_ids.add(first_topic.topic_id)
            
        await progress.insert()
        
    return progress

@router.post("/complete-topic")
async def complete_topic(user_id: str, roadmap_id: str, topic_id: str):
    """
    Mark a topic as complete, update streaks, and unlock the next topic.
    """
    progress = await UserProgress.find_one(
        UserProgress.user_id == user_id,
        UserProgress.roadmap_id == roadmap_id
    )
    
    if not progress:
        raise HTTPException(status_code=404, detail="Progress record not found")
        
    if topic_id in progress.completed_topic_ids:
        return {"message": "Topic already completed", "badges_awarded": []}

    # Mark complete
    progress.topic_states[topic_id] = TopicStatus(
        topic_id=topic_id,
        status="completed",
        completed_at=datetime.now()
    )
    progress.completed_topic_ids.add(topic_id)
    progress.completed_topics_count += 1
    
    # Update Streak
    progress.streak = gamification_service.calculate_streak(progress)
    
    # Check Badges
    new_badges = gamification_service.check_badges(progress)
    
    # Unlock Next
    structure = await RoadmapStructure.find_one(RoadmapStructure.roadmap_id == roadmap_id)
    if structure:
        # Calculate Percentage
        total_topics = sum(len(m.topics) for m in structure.milestones)
        if total_topics > 0:
            progress.total_progress_percentage = (progress.completed_topics_count / total_topics) * 100
            
        gamification_service.unlock_next_topic(progress, structure, topic_id)
        
    await progress.save()
    
    return {
        "status": "completed",
        "progress_percentage": progress.total_progress_percentage,
        "streak_days": progress.streak.current_streak,
        "badges_awarded": new_badges
    }
