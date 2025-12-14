from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from typing import Optional
from database import supabase
from models import UserSignup, UserLogin, AnalyzeRequest, AnalysisResult
from services.github import fetch_repo_data
from services.llm import analyze_codebase
import uuid

app = FastAPI(title="GitMentor AI Backend")

# CORS Configuration
origins = [
    "http://localhost:3000", # React default port
    "http://localhost:5173", # Vite default port
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Authentication Routes ---

@app.post("/auth/signup")
async def signup(user: UserSignup):
    try:
        # Supabase signup
        res = supabase.auth.sign_up({
            "email": user.email, 
            "password": user.password,
            "options": {
                "data": {"full_name": user.full_name}
            }
        })
        if not res.user:
             # Depending on Supabase settings, user might be None if email confirm is On
             # but usually returning res provided basic info.
             pass
        return {"message": "Signup successful. Please check your email for verification if enabled.", "user_id": res.user.id if res.user else None}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/auth/login")
async def login(user: UserLogin):
    try:
        res = supabase.auth.sign_in_with_password({
            "email": user.email, 
            "password": user.password
        })
        return {
            "access_token": res.session.access_token,
            "token_type": "bearer",
            "user": res.user
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- Analysis Routes ---

async def get_current_user_id(authorization: str = Header(None)):
    """
    Helper constraint to extract user from Supabase JWT.
    In a real app, you would verify the JWT signature.
    """
    if not authorization:
         raise HTTPException(status_code=401, detail="Missing Authorization Header")
    
    token = authorization.replace("Bearer ", "")
    try:
        # We can use supabase.auth.get_user(token) to verify
        res = supabase.auth.get_user(token)
        if not res.user:
             raise HTTPException(status_code=401, detail="Invalid Token")
        return res.user.id
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@app.post("/analyze")
async def analyze_repo(request: AnalyzeRequest, user_id: str = Depends(get_current_user_id)):
    """
    Main endpoint to trigger repository analysis.
    1. Receive Repo URL.
    2. Fetch Repo Data via GitHub API.
    3. Run Static Analysis (LLM based for now).
    4. Call LLM for Summary & Roadmap.
    5. Save results to DB.
    """
    
    # 1. Fetch Repo Data
    print(f"--- ANALYZE REQUEST ---")
    print(f"User ID: {user_id}")
    print(f"Repo URL: {request.repo_url}")
    
    try:
        github_data = fetch_repo_data(str(request.repo_url))
        print(f"GitHub Data Fetched: {github_data.keys() if github_data else 'None'}")
    except Exception as e:
        print(f"GitHub Fetch Failed: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to fetch GitHub data: {str(e)}")

    if not github_data:
        raise HTTPException(status_code=400, detail="Could not retrieve repository data.")
    
    # 2. Analysis & LLM Generation
    print("Running LLM Analysis...")
    analysis_result = analyze_codebase(github_data)
    
    # 3. Save to Database
    analysis_id = "unknown"
    
    try:
        # Create Analysis History Record
        analysis_data = {
            "user_id": user_id,
            "repo_url": str(request.repo_url),
            "score": analysis_result.score,
            "summary": analysis_result.summary,
            "roadmap": analysis_result.roadmap, # Supabase handles JSON serialization (list -> jsonb)
            "status": "completed"
        }
        
        data_res = supabase.table("analysis_history").insert(analysis_data).execute()
        
        # Handle potential empty list response if insert fails to return data in some supabase versions/configs
        if data_res.data:
            analysis_id = data_res.data[0]['id']
        else:
            # Fallback
            analysis_id = "unknown"
        
        # Create Analysis Metrics (Storing raw stats for now)
        # We can store the raw github stats as metrics
        metrics_data = [
            {"analysis_id": analysis_id, "metric_name": "stars", "metric_value": str(github_data.get("stars"))},
            {"analysis_id": analysis_id, "metric_name": "language", "metric_value": str(github_data.get("language"))},
            {"analysis_id": analysis_id, "metric_name": "files_analyzed", "metric_value": str(len(github_data.get("file_structure", [])))}
        ]
        # Only insert metrics if we have a valid ID
        if analysis_id != "unknown":
            supabase.table("analysis_metrics").insert(metrics_data).execute()
    except Exception as e:
            print(f"Database Error: {e}")
            # We log it but don't fail the request so user still gets value
            pass

    return {
        "analysis_id": analysis_id,
        "score": analysis_result.score,
        "summary": analysis_result.summary,
        "roadmap": analysis_result.roadmap,
        "message": "Analysis completed successfully"
    }

    # except Exception as e:
    #     print(f"Database Error: {e}")
    #     raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "GitMentor AI Backend is running"}
