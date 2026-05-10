from beanie import Document
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Set
from datetime import datetime, date

class Badge(Document):
    """Badge definitions"""
    slug: str
    name: str
    description: str
    icon_url: str = ""
    requirements: Dict[str, int] = {} # e.g. {"topics_completed": 10}
    
    class Settings:
        name = "badges"
        indexes = ["slug"]

class DailyStreak(BaseModel):
    current_streak: int = 0
    last_activity_date: Optional[date] = None
    max_streak: int = 0

class TopicStatus(BaseModel):
    topic_id: str
    status: str = "locked"  # locked, unlocked, completed
    completed_at: Optional[datetime] = None
    score: int = 0  # Quiz score if applicable

class UserProgress(Document):
    """
    Tracks a user's progress through a specific roadmap.
    One document per user per roadmap.
    """
    user_id: str
    roadmap_id: str
    
    completed_topics_count: int = 0
    total_progress_percentage: float = 0.0
    
    # Map topic_id -> status details
    topic_states: Dict[str, TopicStatus] = {}
    
    # Set of IDs for O(1) lookups
    unlocked_topic_ids: Set[str] = set()
    completed_topic_ids: Set[str] = set()
    
    # Gamification
    streak: DailyStreak = Field(default_factory=DailyStreak)
    badges_earned: List[str] = [] # List of badge slugs
    
    updated_at: datetime = Field(default_factory=datetime.now)

    class Settings:
        name = "user_progress"
        indexes = [
            "user_id",
            "roadmap_id",
            ("user_id", "roadmap_id") # Compound index
        ]
