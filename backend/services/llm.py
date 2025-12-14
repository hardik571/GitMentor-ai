import os
import google.generativeai as genai
from models import AnalysisResult
import typing
import json
import re

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Use a placeholder or warn if not set, though ideally this crashes early or is handled in main
    print("Warning: GEMINI_API_KEY not set")

genai.configure(api_key=api_key)

def structure_repo_data(raw_data: dict) -> str:
    """
    Transforms raw GitHub API data into a highly structured, descriptive 
    text block for the LLM prompt.
    """
    
    files_list = "\n- ".join(raw_data.get("file_structure", []))
    recent_commits = "\n- ".join(raw_data.get("recent_commits", []))
    readme_snippet = raw_data.get("readme_content", "")[:1000] # Truncate to avoid huge context usage
    
    structured_text = f"""
Repository Name: {raw_data.get('name', 'Unknown')}
Description: {raw_data.get('description', 'No description')}
Primary Language: {raw_data.get('language', 'Unknown')}
Stars: {raw_data.get('stars', 0)}
Last Updated: {raw_data.get('last_updated', 'Unknown')}

File Structure (Top Level):
- {files_list}

Recent Commit Messages:
- {recent_commits}

README Preview (First 1000 chars):
{readme_snippet}
"""
    return structured_text

def analyze_codebase(raw_data: dict) -> AnalysisResult:
    """
    Calls Gemini API to analyze the repository data and return a structured result.
    Uses prompt-based JSON enforcement to avoid SDK schema issues.
    """
    
    structured_context = structure_repo_data(raw_data)
    
    system_prompt = """You are an AI Coding Mentor evaluating a student's project. Your goal is to provide honest, actionable, and specific feedback on their practical coding output.

Based on the provided repository details (structure, commit history, readme, and metadata), evaluate the quality of the project.

RETURN ONLY VALID JSON. Do not include markdown formatting like ```json ... ```. 
The JSON must strictly follow this structure:
{
  "score": number, // 0-100 based on completeness, structure, and documentation
  "summary": "string", // Concise, two-sentence summary of the project's current state
  "roadmap": ["string", "string", "string", ...] // 3-5 distinct, highly actionable steps. Be specific to the codebase.
}

Analyze the following project data:
"""
    
    full_prompt = system_prompt + structured_context

    print(f"DEBUG: Using Gemini API Key: {api_key[:5]}... (truncated)")

    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash',
        generation_config=genai.GenerationConfig(
            temperature=0.2,
            # gemini-pro (1.0) might not support response_mime_type="application/json" in all regions/versions
            # keeping it safely removed or basic to avoid 400 errors.
            # Let's try relying purely on prompt for now as 1.0 is stricter.
             
        )
    )

    try:
        response = model.generate_content(full_prompt)
        
        # Robust parsing
        text_response = response.text.strip()
        
        # Remove markdown code blocks if present (common LLM behavior)
        if text_response.startswith("```json"):
            text_response = text_response[7:]
        if text_response.startswith("```"):
            text_response = text_response[3:]
        if text_response.endswith("```"):
            text_response = text_response[:-3]
            
        result_dict = json.loads(text_response.strip())
        
        # Map to Pydantic model to notify main.py efficiently
        # Ensuring keys exist
        return AnalysisResult(
            score=result_dict.get("score", 0),
            summary=result_dict.get("summary", "Analysis available but summary parsing failed."),
            roadmap=result_dict.get("roadmap", ["Check project validity."])
        )
        
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        # Return a fallback/empty result in case of failure to avoid crashing the whole endpoint
        return AnalysisResult(
            score=0,
            summary=f"Analysis failed due to an internal error: {str(e)}",
            roadmap=["Please try again later."]
        )
