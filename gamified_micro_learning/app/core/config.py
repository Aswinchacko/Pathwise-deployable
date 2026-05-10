from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    PROJECT_NAME: str = "Gamified Micro-Learning Service"
    API_V1_STR: str = "/api/v1"

    # MongoDB
    MONGODB_URL: str
    DATABASE_NAME: str

    # Security
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"

    # AI
    GROQ_API_KEY: str

    # Server (8008 = Docker stack; resume-parser uses 8005 in compose / main.py default)
    PORT: int = 8008
    HOST: str = "0.0.0.0"
    DEBUG: bool = False

    # CORS — comma-separated host URLs (include FRONTEND_URL when deploying)
    CORS_ORIGINS_STR: str = (
        "http://localhost:5173,http://localhost:3000,"
        "http://localhost,http://127.0.0.1"
    )

    # External Services (docker network: http://roadmap-api:8000)
    ROADMAP_SERVICE_URL: str = "http://localhost:8000"

    class Config:
        env_file = ".env"
        case_sensitive = True

    @field_validator("CORS_ORIGINS_STR", mode="before")
    @classmethod
    def strip_cors(cls, v):
        if v is None:
            return ""
        return str(v).strip()

    @property
    def CORS_ORIGINS(self) -> List[str]:
        parts = [p.strip() for p in self.CORS_ORIGINS_STR.split(",") if p.strip()]
        # De-dupe while preserving order
        seen = set()
        out = []
        for p in parts:
            if p not in seen:
                seen.add(p)
                out.append(p)
        return out

@lru_cache()
def get_settings():
    return Settings()
