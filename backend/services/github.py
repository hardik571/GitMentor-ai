import os
import requests
import base64

def fetch_repo_data(repo_url: str):
    """
    Fetches public repository data from GitHub API without authentication (rate limited) 
    or using GITHUB_TOKEN if available in env.
    
    Returns a dictionary of raw data to be analyzed.
    """
    
    # Extract owner and repo name from URL
    # Format: https://github.com/owner/repo
    parts = repo_url.rstrip("/").split("/")
    if len(parts) < 2:
        raise ValueError("Invalid GitHub URL")
    
    owner = parts[-2]
    repo = parts[-1].replace(".git", "")
    
    print(f"DEBUG: Parsing URL: {repo_url}")
    print(f"DEBUG: Owner: {owner}, Repo: {repo}")
    
    api_base = f"https://api.github.com/repos/{owner}/{repo}"
    print(f"DEBUG: Fetching from {api_base}")
    headers = {"Accept": "application/vnd.github.v3+json", "User-Agent": "GitMentorAI"}
    
    # Optional: Use token if available to increase rate limit
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    else:
        print("DEBUG: No GITHUB_TOKEN found. Using unauthenticated requests (low rate limit).")
        
    data = {}
    
    try:
        # 1. Get Main Repo Info (stars, description, language, size)
        resp = requests.get(api_base, headers=headers)
        if resp.status_code != 200:
            print(f"ERROR: GitHub API returned {resp.status_code}")
            print(f"Response: {resp.text}")
            raise Exception(f"GitHub API Error: {resp.status_code} - {resp.json().get('message', 'Unknown error')}")
        
        repo_info = resp.json()
        data["name"] = repo_info.get("name")
        data["description"] = repo_info.get("description")
        data["language"] = repo_info.get("language")
        data["stars"] = repo_info.get("stargazers_count")
        data["last_updated"] = repo_info.get("updated_at")
        
        # 2. Get Contents (Root directory structure)
        contents_resp = requests.get(f"{api_base}/contents", headers=headers)
        if contents_resp.status_code == 200:
            files = contents_resp.json()
            if isinstance(files, list):
                data["file_structure"] = [f"{f['name']} ({f['type']})" for f in files]
            else:
                 data["file_structure"] = ["Root is not a directory list (possible file)"]
        
        # 3. Get README
        readme_resp = requests.get(f"{api_base}/readme", headers=headers)
        if readme_resp.status_code == 200:
            readme_json = readme_resp.json()
            if "content" in readme_json:
                # Decode Base64 content
                try:
                    data["readme_content"] = base64.b64decode(readme_json["content"]).decode("utf-8")
                except Exception:
                    data["readme_content"] = "Could not decode README."
        else:
            data["readme_content"] = "No README found."

        # 4. Get Commit Count
        commits_resp = requests.get(f"{api_base}/commits?per_page=5", headers=headers)
        if commits_resp.status_code == 200:
            commits = commits_resp.json()
            if isinstance(commits, list):
                data["recent_commits"] = [c["commit"]["message"] for c in commits]
            else:
                data["recent_commits"] = []
            
    except Exception as e:
        print(f"Error fetching GitHub data: {e}")
        raise e # Re-raise to let main.py handle it with a 400 error
        
    return data
