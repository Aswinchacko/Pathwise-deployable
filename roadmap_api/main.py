from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
from collections import Counter
from typing import List, Optional, Tuple
import pandas as pd
import random
import re
import json
import copy
from datetime import datetime
import uvicorn
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from bson import ObjectId
from bson.errors import InvalidId
import os
import pathlib
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path=pathlib.Path(__file__).resolve().parent / ".env")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"

app = FastAPI(title="Roadmap Generator API", version="1.0.0")

# Health check endpoint
@app.get("/health")
async def health_check():
    try:
        # Test MongoDB connection
        db.admin.command('ping')
        return {"status": "healthy", "service": "roadmap-api", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "service": "roadmap-api", "database": "disconnected", "error": str(e)}

# CORS — FRONTEND_URL for deployed app (comma-separated supported)
_default_origins = ["http://localhost:5173", "http://localhost:3000", "http://localhost", "http://127.0.0.1"]
_frontend = os.getenv("FRONTEND_URL", "").strip()
_cors_extra = [o.strip() for o in _frontend.split(",") if o.strip()] if _frontend else []
_cors_origins = list(dict.fromkeys(_default_origins + _cors_extra))

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB connection (compose sets MONGODB_URI; local dev may use MONGODB_URL)
MONGODB_URL = (
    os.getenv("MONGODB_URL")
    or os.getenv("MONGODB_URI")
    or "mongodb://localhost:27017"
)
DATABASE_NAME = os.getenv("DATABASE_NAME", "pathwise")

# Initialize MongoDB client
client = MongoClient(MONGODB_URL)
db = client[DATABASE_NAME]
roadmap_collection = db["roadmap"]

# Load CSV data from multiple sources
def load_roadmap_datasets():
    """Load roadmap data from multiple CSV sources"""
    datasets = [
        "../comprehensive_roadmap_dataset.csv",
        "../enhanced_roadmap_datasets.csv",
        "cross_domain_roadmaps_520.csv"
    ]
    
    all_roadmaps = []
    
    for dataset_path in datasets:
        try:
            df = pd.read_csv(dataset_path)
            print(f"Loaded {len(df)} roadmaps from {dataset_path}")
            
            for _, row in df.iterrows():
                roadmap_doc = {
                    "csv_id": int(row['id']),
                    "title": row['goal'],
                    "goal": row['goal'],
                    "domain": row['domain'],
                    "roadmap_text": row['roadmap'],
                    "steps": parse_roadmap_steps(row['roadmap']),
                    "created_at": datetime.now(),
                    "source": "csv_import",
                    # Enhanced metadata
                    "difficulty": row.get('difficulty', 'Intermediate'),
                    "estimated_hours": row.get('estimated_hours', 300),
                    "prerequisites": row.get('prerequisites', ''),
                    "learning_outcomes": row.get('learning_outcomes', ''),
                    "dataset_source": dataset_path
                }
                all_roadmaps.append(roadmap_doc)
                
        except FileNotFoundError:
            print(f"Dataset not found: {dataset_path}")
        except Exception as e:
            print(f"Error loading {dataset_path}: {e}")
    
    return all_roadmaps

# Load and store roadmap data
try:
    # Check if we need to load data
    existing_count = roadmap_collection.count_documents({"source": "csv_import"})
    
    if existing_count == 0:
        print("Loading roadmap datasets...")
        all_roadmaps = load_roadmap_datasets()
        
        if all_roadmaps:
            roadmap_collection.insert_many(all_roadmaps)
            print(f"Stored {len(all_roadmaps)} roadmaps in MongoDB from all datasets")
        else:
            print("No roadmap data loaded")
    else:
        print(f"MongoDB already contains {existing_count} roadmaps from datasets")
        
except Exception as e:
    print(f"Error loading roadmap datasets: {e}")

# Pydantic models
def _validate_goal_text(goal: str) -> str:
    """Strip and reject empty, numeric-only, or low-signal gibberish goals."""
    t = goal.strip()
    if not t:
        raise ValueError("Goal cannot be empty.")
    if len(t) < 3:
        raise ValueError("Goal is too short (minimum 3 characters).")
    if len(t) > 400:
        raise ValueError("Goal is too long (maximum 400 characters).")
    if t.isdigit():
        raise ValueError("Enter a descriptive goal, not only numbers.")
    if not any(ch.isalpha() for ch in t):
        raise ValueError(
            "Include at least one letter describing what you want to learn or achieve."
        )
    no_space = "".join(t.split())
    if len(no_space) >= 6:
        top_count = Counter(no_space).most_common(1)[0][1]
        if top_count / len(no_space) > 0.85:
            raise ValueError(
                "Goal looks like random repetition. Use a short sentence or phrase."
            )
    return t


class RoadmapRequest(BaseModel):
    goal: str
    domain: Optional[str] = None
    user_id: Optional[str] = None

    @field_validator("goal")
    @classmethod
    def goal_meaningful(cls, v: str) -> str:
        return _validate_goal_text(v)

class RoadmapResponse(BaseModel):
    id: str
    roadmap_id: Optional[str] = None
    success: Optional[bool] = True
    message: Optional[str] = "Roadmap generated successfully"
    title: str
    goal: str
    domain: str
    steps: List[dict]
    created_at: str
    difficulty: Optional[str] = "Intermediate"
    estimated_hours: Optional[int] = 300
    prerequisites: Optional[str] = ""
    learning_outcomes: Optional[str] = ""
    match_score: Optional[float] = 0.0
    generated_by: Optional[str] = None  # groq | dataset | dataset_fallback

class DomainResponse(BaseModel):
    domains: List[str]

class UserRoadmapsResponse(BaseModel):
    roadmaps: List[dict]

class RefineTopicRequest(BaseModel):
    roadmap_id: str
    user_id: str
    step_index: int
    skill_index: int
    instruction: str = ""
    preset: Optional[str] = None  # simplify | expand | diverge

class RefineTopicResponse(BaseModel):
    success: bool
    message: str
    id: str
    goal: str
    domain: str
    steps: List[dict]
    difficulty: Optional[str] = "Intermediate"
    estimated_hours: Optional[int] = 300
    prerequisites: Optional[str] = ""
    learning_outcomes: Optional[str] = ""
    match_score: Optional[float] = 0.0

# MongoDB is used for storage instead of in-memory


def _groq_api_key() -> str:
    return os.getenv("GROQ_API_KEY", "").strip()


def _extract_json_object(text: str) -> dict:
    """Parse first JSON object from model output (strips optional markdown fences)."""
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```(?:json)?\s*", "", t)
        t = re.sub(r"\s*```$", "", t)
    start = t.find("{")
    end = t.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object in model response")
    return json.loads(t[start : end + 1])


PRESET_HINTS = {
    "simplify": "Make this topic easier: fewer items, plain language, beginner-friendly wording. Prefer 1–3 concise skill lines.",
    "expand": "Break this topic into more detailed, concrete sub-skills (still one phase). Add practical checkpoints.",
    "diverge": "Offer a divergent learning path: related alternatives, optional branches, or adjacent skills worth exploring—still coherent with the roadmap goal.",
}

USER_ROADMAP_SOURCES = ["user_generated", "chat_generated"]


def _find_saved_roadmap_for_user(roadmap_id: str, user_id: str):
    """
    Locate a user-owned roadmap document. Frontend may send logical roadmap_id OR a Mongo _id string;
    user_id may be str or ObjectId in DB.
    """
    id_clauses = [{"roadmap_id": roadmap_id}]
    try:
        if ObjectId.is_valid(roadmap_id):
            id_clauses.append({"_id": ObjectId(roadmap_id)})
    except (InvalidId, TypeError):
        pass

    uid_str = str(user_id).strip() if user_id is not None else ""
    user_clauses = [{"user_id": uid_str}, {"user_id": user_id}]
    if uid_str:
        try:
            if ObjectId.is_valid(uid_str):
                user_clauses.append({"user_id": ObjectId(uid_str)})
        except (InvalidId, TypeError):
            pass

    doc = roadmap_collection.find_one(
        {
            "source": {"$in": USER_ROADMAP_SOURCES},
            "$and": [
                {"$or": user_clauses},
                {"$or": id_clauses},
            ],
        }
    )
    return doc


def _env_truthy(name: str, default: bool = False) -> bool:
    v = os.getenv(name, "")
    if v == "":
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


async def _call_groq_chat(
    system_prompt: str,
    user_prompt: str,
    *,
    temperature: float = 0.4,
    max_tokens: int = 1500,
    timeout_s: float = 90.0,
) -> str:
    key = _groq_api_key()
    if not key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured on the roadmap API. Add it to roadmap_api environment.",
        )
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        r = await client.post(GROQ_API_URL, json=payload, headers=headers)
        if r.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail=f"Groq API error: {r.status_code} {r.text[:500]}",
            )
        data = r.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise HTTPException(status_code=502, detail=f"Unexpected Groq response: {e}")


async def _call_groq_for_refinement(system_prompt: str, user_prompt: str) -> str:
    return await _call_groq_chat(system_prompt, user_prompt, temperature=0.4, max_tokens=1500)


GROQ_ROADMAP_SYSTEM = """You reply with a single JSON object only (no markdown). You design practical, ordered learning/achievement roadmaps for ANY domain: technology, trades, arts, music, sports, fitness, cooking, languages, academics, business, creative hobbies, certifications, career pivots, personal goals — not only IT.

Schema strictly:
{
  "domain": "short human-readable field label (e.g. Pastry Arts, Marathon Training, Mandarin Chinese)",
  "difficulty": "Beginner" | "Intermediate" | "Advanced",
  "estimated_hours": <integer rough total hours>,
  "prerequisites": "one concise string, or empty string",
  "learning_outcomes": "one concise string summarizing what success looks like",
  "steps": [
    { "category": "Phase title", "skills": ["actionable item", "..."] }
  ]
}

Rules:
- 6–12 phases in "steps". Each phase: 4–10 skill strings, specific to the goal.
- Use vocabulary fitting the goal (do not default to programming unless the goal is technical).
- Order phases from foundations → practice → mastery or equivalent natural progression."""

GROQ_GOAL_INTENT_SYSTEM = """You judge whether free text is a plausible learning goal, career direction, skill-building path, hobby progression, certification target, fitness/sport objective, creative pursuit, language learning aim, or similar outcome someone could use a phased roadmap for. Any human language.

NOT a goal: only random digits; meaningless character repetition; keyboard spam; pure insults with no learning intent; obvious gibberish with no direction; empty noise.

IS a goal: concrete or vague but directional ("get better at drawing", "CCNA", "run a half marathon", "become a barista", "learn German for travel").

Output one JSON object only, no markdown fences:
{"is_goal": <true or false>, "message": "<if is_goal is false: one short friendly sentence telling them to describe what they want to learn or achieve; if true: empty string>"}"""


async def _groq_classify_goal_intent(goal: str) -> tuple[bool, str]:
    """
    (True, "") if the model accepts the input as a goal.
    (False, user_message) if rejected.
    On parse/transient API errors (except 503), fail-open as (True, "") so generation can still run.
    """
    if _env_truthy("ROADMAP_SKIP_GOAL_AI_CHECK", False):
        return True, ""
    try:
        raw = await _call_groq_chat(
            GROQ_GOAL_INTENT_SYSTEM,
            (
                "The user entered this as their roadmap goal (may be any language):\n"
                f'"""{goal.strip()}"""\n\n'
                "Could a reasonable step-by-step roadmap be built for this? Answer JSON only."
            ),
            temperature=0.12,
            max_tokens=220,
            timeout_s=45.0,
        )
        data = _extract_json_object(raw)
    except HTTPException as e:
        if e.status_code == 503:
            raise
        print(f"Goal intent classifier HTTP {e.status_code} (allowing goal): {e.detail}")
        return True, ""
    except Exception as e:
        print(f"Goal intent classifier error (allowing goal): {e}")
        return True, ""

    is_goal = data.get("is_goal", data.get("valid", True))
    if isinstance(is_goal, str):
        is_goal = is_goal.strip().lower() in ("true", "yes", "1")
    elif is_goal not in (True, False):
        is_goal = bool(is_goal)

    msg = str(data.get("message", data.get("user_message", ""))).strip()
    if is_goal:
        return True, ""
    if not msg:
        msg = (
            "That does not look like a learnable goal. "
            "Describe in a short phrase what you want to learn or achieve."
        )
    return False, msg


def _normalize_groq_roadmap(obj: dict, goal: str) -> dict:
    """Validate/normalize Groq JSON into Mongo/API roadmap fields."""
    steps_in = obj.get("steps") or []
    steps: List[dict] = []
    for raw in steps_in:
        if not isinstance(raw, dict):
            continue
        cat = str(raw.get("category", "")).strip()
        sk = raw.get("skills") or []
        if isinstance(sk, str):
            sk = [s.strip() for s in sk.split(";") if s.strip()]
        elif isinstance(sk, list):
            sk = [str(s).strip() for s in sk if str(s).strip()]
        else:
            sk = []
        if not cat:
            continue
        if not sk:
            sk = [f"Complete core activities for: {cat}"]
        steps.append({"category": cat, "skills": sk})
    if not steps:
        raise ValueError("Groq returned no usable steps")

    domain = str(obj.get("domain", "")).strip() or "General"
    diff = str(obj.get("difficulty", "Intermediate")).strip() or "Intermediate"
    try:
        est = int(obj.get("estimated_hours", 0))
    except (TypeError, ValueError):
        est = 0
    if est < 1:
        est = max(40, len(steps) * 25)

    pre = obj.get("prerequisites")
    pre_s = str(pre).strip() if pre is not None else ""
    lo = obj.get("learning_outcomes")
    lo_s = str(lo).strip() if lo is not None else f"Structured path toward: {goal}"

    return {
        "domain": domain,
        "difficulty": diff,
        "estimated_hours": est,
        "prerequisites": pre_s,
        "learning_outcomes": lo_s,
        "steps": steps,
    }


async def _generate_full_roadmap_groq(goal: str, domain: Optional[str]) -> dict:
    """Build a full roadmap with Groq for arbitrary (non-dataset) goals."""
    user_block = (
        f"User goal: {goal.strip()}\n"
        f"Optional domain / focus hint (may be empty): {domain.strip() if domain else ''}\n\n"
        "Infer the best domain label if hint is empty. Output JSON only."
    )
    raw_text = await _call_groq_chat(
        GROQ_ROADMAP_SYSTEM,
        user_block,
        temperature=0.45,
        max_tokens=int(os.getenv("GROQ_ROADMAP_MAX_TOKENS", "8192")),
        timeout_s=120.0,
    )
    parsed = _extract_json_object(raw_text)
    return _normalize_groq_roadmap(parsed, goal)


def _should_use_dataset_roadmap(best_score: float, sim: float) -> bool:
    """If true, skip Groq and use CSV match (saves tokens). Off by default."""
    if not _env_truthy("ROADMAP_PREFER_DATASET_MATCH", False):
        return False
    try:
        min_score = float(os.getenv("ROADMAP_CSV_MIN_MATCH_SCORE", "45"))
    except ValueError:
        min_score = 45.0
    try:
        min_sim = float(os.getenv("ROADMAP_CSV_MIN_SIMILARITY", "0.18"))
    except ValueError:
        min_sim = 0.18
    return best_score >= min_score and sim >= min_sim

def parse_roadmap_steps(roadmap_text: str) -> List[dict]:
    """Parse roadmap text into structured steps"""
    steps = []
    
    # Split by | to get main categories
    categories = roadmap_text.split(' | ')
    
    for category in categories:
        if ':' in category:
            category_name, skills_text = category.split(':', 1)
            category_name = category_name.strip()
            # Split skills by semicolon and clean them up
            skills = [skill.strip() for skill in skills_text.split(';') if skill.strip()]
            
            steps.append({
                "category": category_name,
                "skills": skills
            })
    
    return steps

def calculate_semantic_similarity(text1: str, text2: str) -> float:
    """Calculate semantic similarity between two texts using simple word overlap"""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0

def find_best_roadmap(goal: str, domain: Optional[str] = None) -> Tuple[dict, float]:
    """Match pre-built CSV roadmaps; returns (document, internal_score). For weak/non-tech goals, callers should use Groq."""
    try:
        # Build MongoDB query with source prioritization
        query = {"source": "csv_import"}
        if domain:
            query["domain"] = {"$regex": domain, "$options": "i"}
        
        # Get all roadmaps from MongoDB
        roadmaps = list(roadmap_collection.find(query))
        
        if not roadmaps:
            # Fallback to all roadmaps if domain filter returns nothing
            roadmaps = list(roadmap_collection.find({"source": "csv_import"}))
        
        # Empty CSV seed (fresh Atlas, wrong cwd, or missing files) — still generate via Groq;
        # dataset_similarity / optional ROADMAP_PREFER_DATASET_MATCH use this placeholder.
        if not roadmaps:
            synthetic = {
                "_id": None,
                "goal": "",
                "domain": domain or "General",
                "steps": [{"category": "Foundation", "skills": ["Clarify scope and outcomes"]}],
                "roadmap_text": "",
                "difficulty": "Intermediate",
                "estimated_hours": 120,
                "prerequisites": "",
                "learning_outcomes": "",
                "source": "csv_import",
            }
            print(
                "No csv_import roadmaps in MongoDB — using synthetic match so Groq generation can proceed "
                "(seed CSVs or fix working directory if you want dataset-backed matching)."
            )
            return synthetic, 0.0
        
        # Enhanced keyword mappings with synonyms and related terms
        goal_lower = goal.lower()
        best_match = None
        best_score = 0
        
        # Comprehensive keyword mappings
        keyword_mappings = {
            'frontend': ['frontend', 'front-end', 'ui', 'ux', 'react', 'vue', 'angular', 'javascript', 'css', 'html', 'web design', 'client-side', 'browser', 'svelte', 'next.js'],
            'backend': ['backend', 'back-end', 'server', 'api', 'node', 'python', 'java', 'php', 'ruby', 'go', 'server-side', 'database', 'express', 'fastapi', 'django', 'flask'],
            'fullstack': ['fullstack', 'full-stack', 'full stack', 'mern', 'mean', 'lamp', 'end-to-end', 'complete', 'full', 'stack'],
            'data': ['data', 'analytics', 'science', 'scientist', 'analysis', 'machine learning', 'ai', 'ml', 'statistics', 'big data', 'visualization', 'analyst', 'engineer'],
            'devops': ['devops', 'dev ops', 'deployment', 'ci/cd', 'docker', 'kubernetes', 'aws', 'cloud', 'infrastructure', 'automation', 'sre', 'reliability', 'terraform', 'ansible'],
            'mobile': ['mobile', 'ios', 'android', 'react native', 'flutter', 'swift', 'kotlin', 'app development', 'smartphone', 'app', 'native'],
            'python': ['python', 'django', 'flask', 'fastapi', 'pandas', 'numpy', 'data science', 'automation', 'scripting', 'py'],
            'javascript': ['javascript', 'js', 'node', 'react', 'vue', 'angular', 'typescript', 'es6', 'web development', 'nodejs', 'ts'],
            'java': ['java', 'spring', 'hibernate', 'maven', 'gradle', 'enterprise', 'jvm', 'android'],
            'web': ['web', 'website', 'web development', 'html', 'css', 'javascript', 'responsive', 'progressive', 'internet'],
            'cybersecurity': ['security', 'cybersecurity', 'ethical hacking', 'penetration testing', 'vulnerability', 'encryption', 'infosec', 'cyber', 'hacking', 'pentesting'],
            'blockchain': ['blockchain', 'cryptocurrency', 'bitcoin', 'ethereum', 'smart contracts', 'defi', 'web3', 'crypto', 'solidity', 'nft'],
            'game': ['game', 'gaming', 'unity', 'unreal', 'gamedev', 'interactive', 'entertainment', '3d', '2d'],
            'cloud': ['cloud', 'aws', 'azure', 'gcp', 'serverless', 'microservices', 'scalability', 'google cloud', 'amazon web services'],
            'design': ['design', 'ui', 'ux', 'user experience', 'user interface', 'visual', 'graphic', 'prototype', 'figma', 'sketch', 'designer'],
            'qa': ['qa', 'quality assurance', 'testing', 'test automation', 'selenium', 'cypress', 'tester', 'quality'],
            'ai': ['ai', 'artificial intelligence', 'machine learning', 'deep learning', 'ml', 'neural network', 'nlp', 'computer vision'],
            'database': ['database', 'sql', 'mysql', 'postgresql', 'mongodb', 'nosql', 'db', 'data storage'],
            'product': ['product', 'product manager', 'pm', 'product management', 'product owner'],
            'marketing': ['marketing', 'digital marketing', 'seo', 'sem', 'social media', 'content marketing', 'email marketing'],
            'ios': ['ios', 'swift', 'swiftui', 'xcode', 'iphone', 'ipad', 'apple'],
            'android': ['android', 'kotlin', 'java', 'android studio', 'google play']
        }
        
        # Experience level mappings
        experience_keywords = {
            'beginner': ['beginner', 'start', 'learn', 'basic', 'introduction', 'fundamentals'],
            'intermediate': ['intermediate', 'advance', 'improve', 'enhance', 'develop'],
            'advanced': ['advanced', 'expert', 'master', 'professional', 'senior', 'architect']
        }
        
        for roadmap in roadmaps:
            score = 0
            roadmap_goal = roadmap['goal'].lower()
            roadmap_domain = roadmap['domain'].lower()
            roadmap_text = roadmap.get('roadmap_text', '').lower()
            
            # 1. Exact goal match (highest priority)
            if goal_lower == roadmap_goal:
                score += 100  # Perfect match
            elif goal_lower in roadmap_goal:
                score += 50
            elif roadmap_goal in goal_lower:
                score += 40
            
            # 2. Semantic similarity (word overlap)
            semantic_score = calculate_semantic_similarity(goal_lower, roadmap_goal)
            score += semantic_score * 30
            
            # 3. Domain matching (very important)
            if domain:
                domain_lower = domain.lower()
                if domain_lower == roadmap_domain:
                    score += 35
                elif domain_lower in roadmap_domain:
                    score += 20
                elif roadmap_domain in domain_lower:
                    score += 15
            
            # 4. Enhanced keyword category matching
            goal_words = set(goal_lower.split())
            roadmap_goal_words = set(roadmap_goal.split())
            
            # Direct word overlap bonus
            word_overlap = goal_words.intersection(roadmap_goal_words)
            score += len(word_overlap) * 8
            
            for word in goal_words:
                # Category keyword matching with stronger weights
                for category, keywords in keyword_mappings.items():
                    if word in keywords:
                        # Check if category appears in roadmap
                        if category in roadmap_goal:
                            score += 12
                        elif category in roadmap_domain:
                            score += 10
                        elif category in roadmap_text:
                            score += 5
                        
                        # Check for exact keyword match
                        for keyword in keywords:
                            if keyword in roadmap_goal and len(keyword) > 3:
                                score += 6
            
            # 5. Experience level matching
            for level, level_keywords in experience_keywords.items():
                goal_has_level = any(kw in goal_lower for kw in level_keywords)
                roadmap_level = roadmap.get('difficulty', 'Intermediate').lower()
                
                if goal_has_level and level in roadmap_level:
                    score += 15
            
            # 6. Role/title matching
            role_terms = ['developer', 'engineer', 'programmer', 'coder', 'architect', 'specialist', 'designer', 'manager', 'analyst', 'scientist']
            for term in role_terms:
                if term in goal_lower and term in roadmap_goal:
                    score += 8
            
            # 7. Technology/framework specific matching
            goal_technologies = []
            for category, keywords in keyword_mappings.items():
                for keyword in keywords:
                    if keyword in goal_lower and len(keyword) > 3:
                        goal_technologies.append(keyword)
            
            for tech in goal_technologies:
                if tech in roadmap_goal or tech in roadmap_domain:
                    score += 10
                elif tech in roadmap_text:
                    score += 3
            
            # 8. Penalize poor matches and boost good ones
            if score < 5:
                score = score * 0.3  # Heavily penalize very poor matches
            elif score > 50:
                score = score * 1.2  # Boost good matches
            
            # Track best match
            if score > best_score:
                best_score = score
                best_match = roadmap
        
        # Enhanced fallback strategy
        if best_match is None or best_score < 10:
            # Try to find a general match by domain
            if domain:
                domain_matches = [r for r in roadmaps if domain.lower() in r['domain'].lower()]
                if domain_matches:
                    best_match = domain_matches[0]
                else:
                    best_match = roadmaps[0]
            else:
                best_match = roadmaps[0]
        
        print(f"Best match for '{goal}': {best_match['goal']} (score: {best_score})")
        return best_match, float(best_score)

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error finding roadmap in MongoDB: {e}")
        raise HTTPException(status_code=500, detail=f"Error finding roadmap: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Roadmap Generator API is running"}

async def initialize_microlearning(roadmap_id: str, steps: List[dict]):
    """Call micro-learning service to initialize structure"""
    try:
        import httpx
        
        # Transform steps to milestones format
        milestones = []
        for i, step in enumerate(steps):
            milestones.append({
                "id": f"m_{i}",
                "title": step["category"],
                "topics": step["skills"]
            })
            
        async with httpx.AsyncClient(timeout=8.0) as client:
            ml_base = os.environ.get(
                "MICROLEARNING_SERVICE_URL", "http://localhost:8008"
            ).rstrip("/")
            url = f"{ml_base}/api/v1/microlearning/initialize-structure"
            print(f"Initializing microlearning for {roadmap_id} at {url}")
            res = await client.post(url, params={"roadmap_id": roadmap_id}, json=milestones)
            if res.status_code >= 400:
                print(f"Failed to initialize microlearning: {res.text}")
            else:
                print("Microlearning structure initialized successfully")
                
    except Exception as e:
        # Don't fail the roadmap generation if this optional step fails
        print(f"Error initializing microlearning (non-fatal): {e}")

@app.post("/api/roadmap/generate-roadmap", response_model=RoadmapResponse)
async def generate_roadmap(request: RoadmapRequest):
    """Generate a roadmap: Groq AI for any domain by default; optional CSV when ROADMAP_PREFER_DATASET_MATCH=true and match is strong."""
    try:
        ok_goal, reject_msg = await _groq_classify_goal_intent(request.goal)
        if not ok_goal:
            raise HTTPException(status_code=400, detail=reject_msg)

        best_match, internal_score = find_best_roadmap(request.goal, request.domain)
        dataset_sim = calculate_semantic_similarity(
            request.goal.lower(), best_match["goal"].lower()
        )
        use_dataset = _should_use_dataset_roadmap(internal_score, dataset_sim)
        generated_by = "dataset"
        base_id = best_match.get("_id")

        if use_dataset:
            steps = best_match.get("steps", [])
            resolved_domain = best_match["domain"]
            difficulty = best_match.get("difficulty", "Intermediate")
            est_hours = best_match.get("estimated_hours", 300)
            prereq = best_match.get("prerequisites", "")
            outcomes = best_match.get("learning_outcomes", "")
            match_score = round(dataset_sim, 2)
        else:
            try:
                ai = await _generate_full_roadmap_groq(request.goal, request.domain)
                steps = ai["steps"]
                resolved_domain = ai["domain"]
                difficulty = ai["difficulty"]
                est_hours = ai["estimated_hours"]
                prereq = ai["prerequisites"]
                outcomes = ai["learning_outcomes"]
                match_score = 1.0
                generated_by = "groq"
                base_id = None
            except HTTPException:
                raise
            except Exception as groq_err:
                print(f"Groq full roadmap failed, using dataset best_match: {groq_err}")
                steps = best_match.get("steps", [])
                resolved_domain = best_match["domain"]
                difficulty = best_match.get("difficulty", "Intermediate")
                est_hours = best_match.get("estimated_hours", 300)
                prereq = best_match.get("prerequisites", "")
                outcomes = best_match.get("learning_outcomes", "")
                match_score = round(dataset_sim, 2)
                generated_by = "dataset_fallback"
                base_id = best_match.get("_id")

        print(f"Generated roadmap for goal: '{request.goal}'")
        print(f"Source: {generated_by}, domain: {resolved_domain}, dataset_internal_score was: {internal_score:.1f}")
        print(f"Display match_score: {match_score:.2f}, steps: {len(steps)}")

        roadmap_id = f"roadmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}"

        response = RoadmapResponse(
            id=roadmap_id,
            roadmap_id=roadmap_id,
            success=True,
            message="Roadmap generated successfully",
            title=request.goal,
            goal=request.goal,
            domain=resolved_domain,
            steps=steps,
            created_at=datetime.now().isoformat(),
            difficulty=difficulty,
            estimated_hours=est_hours,
            prerequisites=prereq,
            learning_outcomes=outcomes,
            match_score=match_score,
            generated_by=generated_by,
        )

        roadmap_doc = {
            "roadmap_id": roadmap_id,
            "title": request.goal,
            "goal": request.goal,
            "domain": resolved_domain,
            "steps": steps,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "source": "user_generated",
            "user_id": request.user_id,
            "base_roadmap_id": base_id,
            "generation_count": 1,
            "generated_by": generated_by,
        }
        
        # Check if user already has a roadmap for this goal
        if request.user_id:
            existing_roadmap = roadmap_collection.find_one({
                "user_id": request.user_id,
                "goal": request.goal,
                "source": "user_generated"
            })
            
            if existing_roadmap:
                # Update existing roadmap
                roadmap_doc["generation_count"] = existing_roadmap.get("generation_count", 1) + 1
                roadmap_doc["roadmap_id"] = existing_roadmap["roadmap_id"]  # Keep same ID
                roadmap_doc["created_at"] = existing_roadmap["created_at"]  # Keep original creation date
                
                result = roadmap_collection.update_one(
                    {
                        "user_id": request.user_id,
                        "goal": request.goal,
                        "source": "user_generated"
                    },
                    {
                        "$set": {
                            "title": request.goal,  # Update title field
                            "domain": resolved_domain,
                            "steps": steps,
                            "updated_at": datetime.now(),
                            "generation_count": roadmap_doc["generation_count"],
                            "base_roadmap_id": base_id,
                            "generated_by": generated_by,
                            "difficulty": difficulty,
                            "estimated_hours": est_hours,
                            "prerequisites": prereq,
                            "learning_outcomes": outcomes,
                        }
                    }
                )
                
                if result.modified_count > 0:
                    print(f"Updated existing roadmap for user {request.user_id} (generation #{roadmap_doc['generation_count']})")
                else:
                    print(f"No changes made to roadmap for user {request.user_id}")
                
                # Update response with existing roadmap ID
                response.id = existing_roadmap["roadmap_id"]
                response.roadmap_id = existing_roadmap["roadmap_id"]
                
                # Micro-learning is best-effort; do not block HTTP response on micro-learning (8008)
                asyncio.create_task(initialize_microlearning(response.id, steps))
            else:
                # Insert new roadmap
                roadmap_collection.insert_one(roadmap_doc)
                print(f"Created new roadmap for user {request.user_id}")
                asyncio.create_task(initialize_microlearning(roadmap_id, steps))
        else:
            # Insert new roadmap without user_id
            roadmap_collection.insert_one(roadmap_doc)
            print(f"Created new roadmap (no user)")
        
        return response

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error generating roadmap: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating roadmap: {str(e)}")

@app.get("/api/roadmap/roadmaps/domains", response_model=DomainResponse)
async def get_available_domains():
    """Get list of available domains from MongoDB"""
    try:
        # Get unique domains from MongoDB
        domains = roadmap_collection.distinct("domain")
        return DomainResponse(domains=domains)
    except Exception as e:
        print(f"Error getting domains: {e}")
        return DomainResponse(domains=[])

@app.get("/api/roadmap/roadmaps/similar")
async def get_similar_roadmaps(goal: str, domain: Optional[str] = None, limit: int = 5):
    """Get similar roadmaps based on goal from MongoDB"""
    try:
        # Build MongoDB query
        query = {}
        if domain:
            query["domain"] = {"$regex": domain, "$options": "i"}
        
        # Get roadmaps from MongoDB
        roadmaps = list(roadmap_collection.find(query).limit(limit * 2))  # Get more to filter
        
        if not roadmaps:
            return {"roadmaps": []}
        
        # Simple similarity scoring
        goal_lower = goal.lower()
        scored_roadmaps = []
        
        for roadmap in roadmaps:
            score = 0
            roadmap_goal = roadmap['goal'].lower()
            
            # Check for keyword matches
            goal_words = goal_lower.split()
            for word in goal_words:
                if word in roadmap_goal:
                    score += 1
            
            if score > 0:
                # Convert MongoDB document to dict and remove _id
                roadmap_dict = {k: v for k, v in roadmap.items() if k != '_id'}
                scored_roadmaps.append((score, roadmap_dict))
        
        # Sort by score and return top results
        scored_roadmaps.sort(key=lambda x: x[0], reverse=True)
        similar_roadmaps = [roadmap for _, roadmap in scored_roadmaps[:limit]]
        
        return {"roadmaps": similar_roadmaps}
        
    except Exception as e:
        print(f"Error finding similar roadmaps: {e}")
        raise HTTPException(status_code=500, detail=f"Error finding similar roadmaps: {str(e)}")

@app.get("/api/roadmap/roadmaps/recommendations")
async def get_roadmap_recommendations(
    interests: str = "",
    experience_level: str = "intermediate",
    time_commitment: int = 300,
    limit: int = 5
):
    """Get personalized roadmap recommendations based on user preferences"""
    try:
        # Build query based on preferences
        query = {"source": "csv_import"}
        
        # Filter by difficulty if specified
        if experience_level.lower() in ['beginner', 'intermediate', 'advanced']:
            query["difficulty"] = {"$regex": experience_level, "$options": "i"}
        
        # Get roadmaps from MongoDB
        roadmaps = list(roadmap_collection.find(query))
        
        if not roadmaps:
            return {"recommendations": []}
        
        # Score roadmaps based on preferences
        scored_roadmaps = []
        interests_lower = interests.lower()
        
        for roadmap in roadmaps:
            score = 0
            roadmap_goal = roadmap['goal'].lower()
            roadmap_domain = roadmap['domain'].lower()
            roadmap_text = roadmap.get('roadmap_text', '').lower()
            
            # Interest matching
            if interests:
                interest_words = interests_lower.split()
                for word in interest_words:
                    if word in roadmap_goal:
                        score += 10
                    elif word in roadmap_domain:
                        score += 8
                    elif word in roadmap_text:
                        score += 5
            
            # Time commitment matching
            estimated_hours = roadmap.get('estimated_hours', 300)
            if estimated_hours:
                time_diff = abs(estimated_hours - time_commitment)
                time_score = max(0, 10 - (time_diff / 50))  # Closer to preferred time = higher score
                score += time_score
            
            # Add some randomness for diversity
            score += random.uniform(0, 5)
            
            if score > 0:
                roadmap_dict = {k: v for k, v in roadmap.items() if k != '_id'}
                roadmap_dict['recommendation_score'] = round(score, 2)
                scored_roadmaps.append((score, roadmap_dict))
        
        # Sort by score and return top results
        scored_roadmaps.sort(key=lambda x: x[0], reverse=True)
        recommendations = [roadmap for _, roadmap in scored_roadmaps[:limit]]
        
        return {"recommendations": recommendations}
        
    except Exception as e:
        print(f"Error getting roadmap recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting recommendations: {str(e)}")

@app.get("/api/roadmap/roadmaps/user/{user_id}", response_model=UserRoadmapsResponse)
async def get_user_roadmaps(user_id: str):
    """Get saved roadmaps for a user from MongoDB"""
    try:
        # Get user roadmaps from MongoDB
        # Include roadmaps created from the chatbot (chat_generated) and the generator (user_generated)
        user_roadmaps = list(roadmap_collection.find(
            {"user_id": user_id, "source": {"$in": ["user_generated", "chat_generated"]}}
        ).sort("updated_at", -1))  # Sort by updated_at to show most recently modified first
        
        # Convert MongoDB documents to dict format
        roadmaps = []
        for roadmap in user_roadmaps:
            roadmap_id = roadmap.get("roadmap_id") or roadmap.get("id") or str(roadmap.get("_id"))
            goal = roadmap.get("goal", "")
            roadmap_dict = {
                "_id": str(roadmap["_id"]),
                "id": roadmap_id,
                "title": roadmap.get("title", goal),  # Use title field, fallback to goal
                "goal": goal,
                "domain": roadmap.get("domain", "General"),
                "steps": roadmap.get("steps", []),
                "created_at": roadmap.get("created_at", datetime.now()).isoformat(),
                "updated_at": roadmap.get("updated_at", roadmap.get("created_at", datetime.now())).isoformat(),
                "generation_count": roadmap.get("generation_count", 1)
            }
            roadmaps.append(roadmap_dict)
        
        return UserRoadmapsResponse(roadmaps=roadmaps)
        
    except Exception as e:
        print(f"Error getting user roadmaps: {e}")
        return UserRoadmapsResponse(roadmaps=[])

@app.get("/api/roadmap/roadmaps/all")
async def get_all_generated_roadmaps(limit: int = 50, skip: int = 0):
    """Get all generated roadmaps from MongoDB"""
    try:
        # Get all user-generated roadmaps
        roadmaps = list(roadmap_collection.find(
            {"source": "user_generated"}
        ).sort("updated_at", -1).skip(skip).limit(limit))
        
        # Convert MongoDB documents to dict format
        roadmap_list = []
        for roadmap in roadmaps:
            roadmap_id = roadmap.get("roadmap_id") or roadmap.get("id") or str(roadmap.get("_id"))
            goal = roadmap.get("goal", "")
            roadmap_dict = {
                "_id": str(roadmap["_id"]),
                "id": roadmap_id,
                "title": roadmap.get("title", goal),  # Use title field, fallback to goal
                "goal": goal,
                "domain": roadmap.get("domain", "General"),
                "steps": roadmap.get("steps", []),
                "created_at": roadmap.get("created_at", datetime.now()).isoformat(),
                "updated_at": roadmap.get("updated_at", roadmap.get("created_at", datetime.now())).isoformat(),
                "generation_count": roadmap.get("generation_count", 1),
                "user_id": roadmap.get("user_id")
            }
            roadmap_list.append(roadmap_dict)
        
        # Get total count
        total_count = roadmap_collection.count_documents({"source": "user_generated"})
        
        return {
            "roadmaps": roadmap_list,
            "total": total_count,
            "limit": limit,
            "skip": skip
        }
        
    except Exception as e:
        print(f"Error getting all roadmaps: {e}")
        return {"roadmaps": [], "total": 0, "limit": limit, "skip": skip}

@app.get("/api/roadmap/resources/domain/{domain}")
async def get_resources_by_domain(domain: str):
    """Get learning resources for a specific domain"""
    try:
        # Get roadmaps for the domain
        roadmaps = list(roadmap_collection.find({
            "domain": {"$regex": domain, "$options": "i"}
        }).limit(10))
        
        if not roadmaps:
            return {"resources": [], "skills": []}
        
        # Extract all skills from roadmaps
        all_skills = set()
        for roadmap in roadmaps:
            if roadmap.get('steps'):
                for step in roadmap['steps']:
                    if step.get('skills'):
                        all_skills.update(step['skills'])
        
        # Convert to list and return
        skills_list = list(all_skills)
        
        return {
            "domain": domain,
            "skills": skills_list,
            "roadmap_count": len(roadmaps),
            "message": f"Found {len(skills_list)} skills for {domain} domain"
        }
        
    except Exception as e:
        print(f"Error getting domain resources: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting domain resources: {str(e)}")

@app.get("/api/roadmap/resources/skills")
async def get_all_skills():
    """Get all unique skills from all roadmaps"""
    try:
        # Get all roadmaps
        roadmaps = list(roadmap_collection.find({}))
        
        # Extract all skills
        all_skills = set()
        for roadmap in roadmaps:
            if roadmap.get('steps'):
                for step in roadmap['steps']:
                    if step.get('skills'):
                        all_skills.update(step['skills'])
        
        # Convert to list and return
        skills_list = list(all_skills)
        
        return {
            "skills": skills_list,
            "total_skills": len(skills_list),
            "total_roadmaps": len(roadmaps)
        }
        
    except Exception as e:
        print(f"Error getting all skills: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting all skills: {str(e)}")

@app.post("/api/roadmap/refine-topic", response_model=RefineTopicResponse)
async def refine_roadmap_topic(request: RefineTopicRequest):
    """
    Use AI to rewrite or expand the skill at (step_index, skill_index) for a saved user roadmap.
    Persists updated steps to MongoDB.
    """
    try:
        doc = _find_saved_roadmap_for_user(request.roadmap_id, request.user_id)
        if not doc:
            raise HTTPException(
                status_code=404,
                detail=(
                    "Could not find this roadmap for your account. "
                    "Open “Saved Roadmaps”, load it again, or generate while signed in. "
                    "If you just updated the API, restart the roadmap service on port 8000."
                ),
            )

        steps = copy.deepcopy(doc.get("steps") or [])
        if request.step_index < 0 or request.step_index >= len(steps):
            raise HTTPException(status_code=400, detail="Invalid step_index")
        phase = steps[request.step_index]
        skills = phase.get("skills") or []
        if request.skill_index < 0 or request.skill_index >= len(skills):
            raise HTTPException(status_code=400, detail="Invalid skill_index")

        current_skill = skills[request.skill_index]
        category = phase.get("category", "Phase")
        goal = doc.get("goal", "")
        domain = doc.get("domain", "General")

        preset_extra = ""
        if request.preset and request.preset in PRESET_HINTS:
            preset_extra = PRESET_HINTS[request.preset]
        user_bits = (request.instruction or "").strip()
        combined = "\n".join(
            x for x in [preset_extra, user_bits] if x
        )
        if not combined:
            combined = "Improve clarity and learning value of this skill line."

        phase_context = {
            "category": category,
            "all_skills_in_phase": skills,
            "target_index": request.skill_index,
            "target_skill": current_skill,
        }

        system_prompt = """You are an expert curriculum designer. Output ONLY valid JSON with this shape:
{"replacement_skills": ["string", ...], "assistant_note": "short optional note for the learner"}
Rules:
- replacement_skills replaces ONLY the target skill (one list item can become one or more strings).
- Each string is a single concise skill/topic line (no numbering in the string).
- Keep items relevant to the roadmap goal and phase.
- Do not repeat the entire roadmap—only the replacement lines for that one slot.
- assistant_note: 1 sentence max, optional."""

        user_prompt = f"""Roadmap goal: {goal}
Domain: {domain}
Phase JSON: {json.dumps(phase_context)}
Learner request: {combined}

Return JSON only."""

        raw = await _call_groq_for_refinement(system_prompt, user_prompt)
        try:
            parsed = _extract_json_object(raw)
        except (json.JSONDecodeError, ValueError) as e:
            raise HTTPException(
                status_code=502,
                detail=f"Model did not return valid JSON: {e}; raw={raw[:400]}",
            )

        replacement = parsed.get("replacement_skills")
        if not isinstance(replacement, list) or not all(
            isinstance(s, str) and s.strip() for s in replacement
        ):
            raise HTTPException(
                status_code=502,
                detail="Model response missing non-empty replacement_skills array",
            )
        replacement = [s.strip() for s in replacement if s.strip()]

        new_skills = skills[: request.skill_index] + replacement + skills[request.skill_index + 1 :]
        steps[request.step_index] = {**phase, "skills": new_skills}

        roadmap_collection.update_one(
            {"_id": doc["_id"]},
            {
                "$set": {
                    "steps": steps,
                    "updated_at": datetime.now(),
                }
            },
        )

        note = parsed.get("assistant_note") or "Topic updated."
        return RefineTopicResponse(
            success=True,
            message=str(note)[:500],
            id=request.roadmap_id,
            goal=goal,
            domain=domain,
            steps=steps,
            difficulty=doc.get("difficulty", "Intermediate"),
            estimated_hours=doc.get("estimated_hours", 300),
            prerequisites=doc.get("prerequisites", "") or "",
            learning_outcomes=doc.get("learning_outcomes", "") or "",
            match_score=float(doc.get("match_score", 0) or 0),
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error refining topic: {e}")
        raise HTTPException(status_code=500, detail=f"Error refining topic: {str(e)}")


@app.delete("/api/roadmap/roadmaps/{roadmap_id}")
async def delete_roadmap(roadmap_id: str, user_id: str):
    """Delete a saved roadmap from MongoDB"""
    try:
        # Delete roadmap from MongoDB
        result = roadmap_collection.delete_one({
            "roadmap_id": roadmap_id,
            "user_id": user_id,
            "source": {"$in": ["user_generated", "chat_generated"]},
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Roadmap not found")
        
        return {"message": "Roadmap deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting roadmap: {e}")
        raise HTTPException(status_code=500, detail=f"Error deleting roadmap: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
