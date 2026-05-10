from datetime import datetime, date
from typing import List, Optional
from app.models.user import UserProgress, TopicStatus, DailyStreak
from app.models.content import RoadmapStructure

class GamificationService:
    
    @staticmethod
    def calculate_streak(current_progress: UserProgress) -> DailyStreak:
        """Updates streak logic based on activity today"""
        today = date.today()
        streak = current_progress.streak
        
        if streak.last_activity_date == today:
            return streak # Already active today
            
        if streak.last_activity_date:
            delta = (today - streak.last_activity_date).days
            if delta == 1:
                # Consecutive day
                streak.current_streak += 1
            elif delta > 1:
                # Streak broken
                streak.current_streak = 1
        else:
            # First ever activity
            streak.current_streak = 1
            
        streak.last_activity_date = today
        if streak.current_streak > streak.max_streak:
            streak.max_streak = streak.current_streak
            
        return streak

    @staticmethod
    def unlock_next_topic(progress: UserProgress, roadmap_structure: RoadmapStructure, current_topic_id: str):
        """
        Finds the next topic in the sequence and unlocks it.
        This assumes sequential linear progression for MVP.
        """
        all_topics = []
        # Flatten structure to find order
        for milestone in roadmap_structure.milestones:
            for topic in milestone.topics:
                all_topics.append(topic.topic_id)
        
        try:
            current_index = all_topics.index(current_topic_id)
            if current_index + 1 < len(all_topics):
                next_topic_id = all_topics[current_index + 1]
                
                # Unlock it
                if next_topic_id not in progress.topic_states:
                    progress.topic_states[next_topic_id] = TopicStatus(
                        topic_id=next_topic_id,
                        status="unlocked"
                    )
                    progress.unlocked_topic_ids.add(next_topic_id)
        except ValueError:
            pass # Topic not found in structure

    @staticmethod
    def check_badges(progress: UserProgress) -> List[str]:
        """
        Simple rule engine for badges.
        Returns list of newly awarded badge slugs.
        """
        new_badges = []
        
        # Rule: First topic
        if progress.completed_topics_count == 1 and "first_step" not in progress.badges_earned:
            new_badges.append("first_step")
            progress.badges_earned.append("first_step")
            
        # Rule: 7 Day Streak
        if progress.streak.current_streak >= 7 and "week_warrior" not in progress.badges_earned:
            new_badges.append("week_warrior")
            progress.badges_earned.append("week_warrior")
            
        return new_badges

gamification_service = GamificationService()
