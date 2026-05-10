from beanie import Document, Link
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

class ContentType(str, Enum):
    TEXT = "text"
    CODE = "code"
    QUIZ = "quiz"

class MicroTopic(BaseModel):
    """A single atomic unit of learning (e.g., 5-min read)"""
    topic_id: str
    title: str
    short_explanation: str
    key_points: List[str]
    example: str = ""
    challenge: str = ""
    estimated_duration_minutes: int = 5
    content_type: ContentType = ContentType.TEXT
    slides: List[Dict[str, str]] = [] # For social-media style posts (e.g. [{"title": "Intro", "content": "..."}])
    
    # Metadata for AI generation tracking
    generated_at: Optional[datetime] = None
    is_active: bool = True

class MilestoneContent(BaseModel):
    """Collection of topics for a specific milestone"""
    milestone_id: str
    title: str
    topics: List[MicroTopic] = []

class RoadmapStructure(Document):
    """
    Stores the generated micro-learning structure for a roadmap.
    Maps roadmap_id -> milestones -> topics.
    """
    roadmap_id: str
    
    # Stores the full content tree
    milestones: List[MilestoneContent] = []
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Settings:
        name = "roadmap_structures"
        indexes = ["roadmap_id"]

class MicroLearningContent(Document):
    """
    Standalone collection if we want to query individual topics easier.
    (Optional, but keeping for flexibility if we want to share topics across roadmaps)
    """
    topic_id: str
    milestone_id: str
    roadmap_id: str
    data: MicroTopic
    
    created_at: datetime = Field(default_factory=datetime.now)

    class Settings:
        name = "micro_learning_content"
        indexes = ["topic_id", "roadmap_id"]
