from pydantic import BaseModel, EmailStr, HttpUrl, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- Authentication Models ---
class UserSignup(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# --- Analysis Models ---
class AnalyzeRequest(BaseModel):
    repo_url: HttpUrl

# --- Gemini Structured Output Model ---
class AnalysisResult(BaseModel):
    score: int = Field(..., description="The final numeric score between 0 and 100.")
    summary: str = Field(..., description="A short (two-sentence) evaluation describing the repository's current quality.")
    # Roadmap changed from List[AnalysisStep] to List[str] per Chunk 2 requirements
    roadmap: List[str] = Field(..., description="An array of 3-5 highly actionable, personalized steps for the student to follow, acting as an AI Coding Mentor's guidance.")

# --- Database Models (Pydantic representation for responses) ---
class AnalysisHistoryRead(BaseModel):
    id: str
    user_id: str
    repo_url: str
    score: int
    summary: str
    roadmap: List[str]
    created_at: datetime
    status: str
