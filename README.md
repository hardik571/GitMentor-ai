<p align="center">
  <h1 align="center">🧠 GitMentor AI</h1>
  <p align="center">
    <strong>Your AI-Powered Coding Mentor — Analyze GitHub Repos & Get Personalized Roadmaps</strong>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/React-18.2-61DAFB?style=for-the-badge&logo=react&logoColor=white" alt="React" />
    <img src="https://img.shields.io/badge/FastAPI-0.109-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/Gemini_AI-2.5_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini" />
    <img src="https://img.shields.io/badge/Supabase-Auth_&_DB-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase" />
    <img src="https://img.shields.io/badge/Vite-5.0-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
    <img src="https://img.shields.io/badge/TailwindCSS-3.3-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind" />
  </p>
</p>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Getting Started](#-getting-started)
  - [Backend Setup](#1-backend-setup)
  - [Frontend Setup](#2-frontend-setup)
  - [Database Setup](#3-database-setup-supabase)
- [Environment Variables](#-environment-variables)
- [API Reference](#-api-reference)
- [Database Schema](#-database-schema)
- [How It Works](#-how-it-works)
- [Screenshots](#-screenshots)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 Overview

**GitMentor AI** is a full-stack web application that acts as an **AI-powered coding mentor**. Users submit a public GitHub repository URL, and the app fetches repository metadata via the GitHub API, then sends it to **Google Gemini AI** for deep analysis. The result is a numeric quality score (0–100), an executive summary, and a personalized, actionable roadmap of 3–5 steps to improve the codebase.

It's designed for **students and developers** who want honest, structured feedback on their projects — like having a senior developer review your code, 24/7.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 **Authentication** | Full signup/login flow powered by Supabase Auth (email + password) |
| 📊 **AI Code Analysis** | Gemini 2.5 Flash evaluates repo structure, commit history, README quality & more |
| 🎯 **Quality Score** | Numeric score (0–100) based on completeness, structure, and documentation |
| 🗺️ **Personalized Roadmap** | 3–5 actionable, codebase-specific improvement steps |
| 📝 **Executive Summary** | Concise two-sentence evaluation of the project's current state |
| 📜 **Analysis History** | All past analyses stored in Supabase and displayed in a sidebar |
| 🛡️ **Row-Level Security** | Users can only view their own analysis history (Supabase RLS) |
| 🔄 **Protected Routes** | Dashboard is auth-gated; unauthenticated users are redirected to login |
| ⚡ **Real-time Auth State** | Session management via Supabase's `onAuthStateChange` listener |

---

## 🛠️ Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| **React 18** | UI library for building the SPA |
| **Vite 5** | Lightning-fast build tool & dev server |
| **Tailwind CSS 3** | Utility-first CSS framework for styling |
| **React Router DOM 6** | Client-side routing (`/auth`, `/dashboard`) |
| **Axios** | HTTP client for API calls to the backend |
| **Lucide React** | Beautiful icon library |
| **Supabase JS Client** | Frontend auth & direct DB queries for history |

### Backend
| Technology | Purpose |
|---|---|
| **FastAPI** | High-performance Python REST API framework |
| **Uvicorn** | ASGI server for running FastAPI |
| **Pydantic v2** | Request/response validation & serialization |
| **Google Generative AI** | Gemini 2.5 Flash for AI-powered code analysis |
| **Supabase Python Client** | Database operations & auth token verification |
| **Requests** | HTTP client for GitHub API calls |
| **python-dotenv** | Environment variable management |

### Infrastructure
| Technology | Purpose |
|---|---|
| **Supabase** | PostgreSQL database, authentication, and Row-Level Security |
| **GitHub API v3** | Fetching repository metadata, file structure, README, and commits |
| **Google Gemini AI** | LLM backbone for intelligent code analysis |

---

## 🏗️ Architecture

```
┌─────────────────────┐         ┌─────────────────────┐        ┌──────────────────┐
│                     │  HTTP   │                     │  REST  │                  │
│   React Frontend    │────────▶│   FastAPI Backend    │───────▶│  GitHub API v3   │
│   (Vite + Tailwind) │         │   (Python)          │        │                  │
│                     │◀────────│                     │        └──────────────────┘
└────────┬────────────┘         └────────┬────────────┘
         │                               │
         │  Auth & History               │  Auth Verify & DB Write
         │                               │
         ▼                               ▼
┌─────────────────────┐         ┌──────────────────┐
│                     │         │                  │
│  Supabase           │         │  Google Gemini   │
│  (Auth + PostgreSQL)│         │  AI (2.5 Flash)  │
│                     │         │                  │
└─────────────────────┘         └──────────────────┘
```

### Request Flow

1. **User** signs up / logs in via the React frontend (Supabase Auth directly)
2. **User** submits a GitHub repo URL on the Dashboard
3. **Frontend** sends a `POST /analyze` request with the JWT token to the FastAPI backend
4. **Backend** verifies the JWT via Supabase, then fetches repo data from the GitHub API
5. **Backend** structures the repo data and sends it to Gemini AI for analysis
6. **Gemini** returns a JSON response with score, summary, and roadmap
7. **Backend** saves the results to Supabase (analysis_history + analysis_metrics tables)
8. **Backend** returns the analysis results to the frontend
9. **Frontend** displays the score, summary, and roadmap, and refreshes the history sidebar

---

## 📁 Project Structure

```
GitMentor-AI/
├── backend/
│   ├── main.py                  # FastAPI application entry point & route definitions
│   ├── models.py                # Pydantic models for request/response validation
│   ├── database.py              # Supabase client initialization
│   ├── schema.sql               # PostgreSQL schema (tables, triggers, RLS policies)
│   ├── requirements.txt         # Python dependencies
│   ├── .env                     # Backend environment variables (not committed)
│   ├── .gitignore               # Backend gitignore
│   └── services/
│       ├── github.py            # GitHub API integration (fetch repo metadata)
│       └── llm.py               # Gemini AI integration (code analysis & scoring)
│
├── frontend/
│   ├── index.html               # HTML entry point
│   ├── package.json             # Node.js dependencies & scripts
│   ├── vite.config.js           # Vite configuration
│   ├── tailwind.config.js       # Tailwind CSS configuration
│   ├── postcss.config.js        # PostCSS configuration
│   ├── .env                     # Frontend environment variables (not committed)
│   ├── .gitignore               # Frontend gitignore
│   └── src/
│       ├── main.jsx             # React entry point, routing & ProtectedRoute component
│       ├── index.css            # Tailwind CSS imports
│       ├── supabaseClient.js    # Supabase client initialization
│       └── components/
│           ├── LoginPage.jsx    # Authentication UI (Sign Up / Sign In)
│           └── Dashboard.jsx    # Main dashboard with analysis form, results & history
│
└── README.md                    # This file
```

---

## 📌 Prerequisites

Before you begin, ensure you have the following installed:

- **Node.js** (v18 or higher) — [Download](https://nodejs.org/)
- **Python** (v3.10 or higher) — [Download](https://www.python.org/)
- **pip** (comes with Python)
- **Git** — [Download](https://git-scm.com/)

You will also need accounts on:

- **[Supabase](https://supabase.com/)** — Free tier available (for Auth & PostgreSQL)
- **[Google AI Studio](https://aistudio.google.com/)** — To get a Gemini API key
- **[GitHub](https://github.com/settings/tokens)** — To generate a Personal Access Token (optional, increases API rate limits)

---

## 🚀 Getting Started

### 1. Backend Setup

```bash
# Clone the repository
git clone https://github.com/hardik571/GitMentor-ai.git
cd GitMentor-ai/backend

# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create the .env file (see Environment Variables section below)
# Then start the server
uvicorn main:app --reload --port 8000
```

The backend will be running at: **http://localhost:8000**

You can verify it's working by visiting **http://localhost:8000** — you should see:
```json
{"message": "GitMentor AI Backend is running"}
```

### 2. Frontend Setup

```bash
# Open a new terminal
cd GitMentor-ai/frontend

# Install dependencies
npm install

# Create the .env file (see Environment Variables section below)
# Then start the dev server
npm run dev
```

The frontend will be running at: **http://localhost:5173**

### 3. Database Setup (Supabase)

1. Go to [supabase.com](https://supabase.com) and create a new project
2. Navigate to the **SQL Editor** in your Supabase dashboard
3. Copy the contents of `backend/schema.sql` and execute it
4. This will create:
   - `profiles` table (auto-populated on user signup via trigger)
   - `analysis_history` table (stores all analysis results)
   - `analysis_metrics` table (stores granular metrics per analysis)
   - Row-Level Security policies for all tables

---

## 🔑 Environment Variables

### Backend (`backend/.env`)

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# Google Gemini AI
GEMINI_API_KEY=your_gemini_api_key

# GitHub (optional — increases rate limit from 60 to 5000 req/hr)
GITHUB_TOKEN=your_github_personal_access_token
```

### Frontend (`frontend/.env`)

```env
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

> ⚠️ **Important:** Never commit `.env` files to version control. Both `.gitignore` files are pre-configured to exclude them.

---

## 📡 API Reference

### Base URL: `http://localhost:8000`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/` | ❌ | Health check — returns running status |
| `POST` | `/auth/signup` | ❌ | Register a new user |
| `POST` | `/auth/login` | ❌ | Login and receive a JWT access token |
| `POST` | `/analyze` | ✅ Bearer Token | Submit a repo URL for AI analysis |

### `POST /auth/signup`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "message": "Signup successful. Please check your email for verification if enabled.",
  "user_id": "uuid-string"
}
```

### `POST /auth/login`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "user": { ... }
}
```

### `POST /analyze`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "repo_url": "https://github.com/username/repository"
}
```

**Response:**
```json
{
  "analysis_id": "uuid-string",
  "score": 72,
  "summary": "This project demonstrates solid fundamental structure with a well-organized file hierarchy. However, it lacks comprehensive documentation and testing infrastructure.",
  "roadmap": [
    "Add a detailed README.md with setup instructions and usage examples",
    "Implement unit tests for core business logic using pytest",
    "Set up CI/CD pipeline with GitHub Actions for automated testing",
    "Add proper error handling and input validation across all endpoints",
    "Create API documentation using FastAPI's built-in Swagger support"
  ],
  "message": "Analysis completed successfully"
}
```

---

## 🗄️ Database Schema

The app uses **Supabase PostgreSQL** with three tables:

### `profiles`
| Column | Type | Description |
|--------|------|-------------|
| `id` | `uuid` (PK) | References `auth.users` |
| `email` | `text` | User's email |
| `full_name` | `text` | User's display name |
| `created_at` | `timestamptz` | Account creation timestamp |

> Auto-populated via a database trigger when a new user signs up through Supabase Auth.

### `analysis_history`
| Column | Type | Description |
|--------|------|-------------|
| `id` | `uuid` (PK) | Auto-generated UUID |
| `user_id` | `uuid` (FK) | References `auth.users` |
| `repo_url` | `text` | The analyzed repository URL |
| `score` | `integer` | AI-generated quality score (0–100) |
| `summary` | `text` | Two-sentence executive summary |
| `roadmap` | `jsonb` | Array of actionable improvement steps |
| `status` | `text` | `pending`, `completed`, or `failed` |
| `created_at` | `timestamptz` | Analysis timestamp |

### `analysis_metrics`
| Column | Type | Description |
|--------|------|-------------|
| `id` | `uuid` (PK) | Auto-generated UUID |
| `analysis_id` | `uuid` (FK) | References `analysis_history` (cascade delete) |
| `metric_name` | `text` | Metric key (e.g., `stars`, `language`, `files_analyzed`) |
| `metric_value` | `text` | Metric value |
| `created_at` | `timestamptz` | Record timestamp |

### Row-Level Security (RLS)

- **Profiles:** Publicly viewable; users can only update their own profile
- **Analysis History:** Users can only view and insert their own analysis records
- **Analysis Metrics:** Users can only view metrics linked to their own analyses

---

## ⚙️ How It Works

```mermaid
sequenceDiagram
    participant U as User
    participant FE as React Frontend
    participant BE as FastAPI Backend
    participant GH as GitHub API
    participant AI as Gemini AI
    participant DB as Supabase DB

    U->>FE: Enter GitHub Repo URL
    FE->>BE: POST /analyze (JWT + repo_url)
    BE->>BE: Verify JWT via Supabase
    BE->>GH: GET /repos/{owner}/{repo}
    GH-->>BE: Repo info (stars, language, etc.)
    BE->>GH: GET /repos/{owner}/{repo}/contents
    GH-->>BE: File structure
    BE->>GH: GET /repos/{owner}/{repo}/readme
    GH-->>BE: README content (Base64)
    BE->>GH: GET /repos/{owner}/{repo}/commits
    GH-->>BE: Recent 5 commits
    BE->>BE: Structure data into analysis prompt
    BE->>AI: Send structured prompt
    AI-->>BE: JSON {score, summary, roadmap}
    BE->>DB: INSERT into analysis_history
    BE->>DB: INSERT into analysis_metrics
    BE-->>FE: Return {score, summary, roadmap}
    FE->>FE: Display results + refresh history
```

### Data Collected from GitHub

| Data Point | API Endpoint | Usage |
|---|---|---|
| Repo name, description, language, stars | `/repos/{owner}/{repo}` | Context for AI evaluation |
| Top-level file structure | `/repos/{owner}/{repo}/contents` | Assess project organization |
| README content | `/repos/{owner}/{repo}/readme` | Evaluate documentation quality |
| Recent 5 commit messages | `/repos/{owner}/{repo}/commits?per_page=5` | Assess commit quality & frequency |

---

## 🖼️ Screenshots

> _Coming soon — screenshots of the Login page, Dashboard, Analysis results, and History sidebar._

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Ideas for Contribution

- 🌙 Dark mode support
- 📊 Detailed analytics dashboard with charts
- 🔗 Support for GitLab and Bitbucket repositories
- 📄 PDF/Markdown export of analysis reports
- 🧪 Unit and integration tests
- 🚀 Deployment configurations (Docker, Vercel, Railway)
- 🔔 Email notifications for completed analyses

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/hardik571">Hardik</a>
</p>
