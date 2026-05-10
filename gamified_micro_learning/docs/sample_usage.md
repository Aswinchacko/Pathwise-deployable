# Gamified Micro-Learning Service API Usage

## Base URL
`http://localhost:8006/api/v1`

## 1. Generate AI Content for a Topic
**POST** `/microlearning/generate`
```json
{
  "title": "Introduction to React Hooks",
  "context": "Frontend Development - Intermediate Level",
  "difficulty": "Intermediate"
}
```
**Response:**
```json
{
  "topic_id": "topic_12345...",
  "title": "Introduction to React Hooks",
  "short_explanation": "Hooks are functions that let you...",
  "key_points": ["useState", "useEffect", "Rules of Hooks"],
  "challenge": "Create a counter component using useState.",
  "estimated_duration_minutes": 5
}
```

## 2. Get Progress
**GET** `/microlearning/progress/{user_id}/{roadmap_id}`
**Response:**
```json
{
  "total_progress_percentage": 25.0,
  "streak": {
    "current_streak": 3,
    "max_streak": 5
  },
  "badges_earned": ["first_step"],
  "unlocked_topic_ids": ["topic_A", "topic_B"]
}
```

## 3. Complete a Topic
**POST** `/microlearning/complete-topic`
**Query Params**: `user_id`, `roadmap_id`, `topic_id`
**Response:**
```json
{
  "status": "completed",
  "progress_percentage": 30.0,
  "streak_days": 4,
  "badges_awarded": ["week_warrior"]
}
```
