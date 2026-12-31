# CareerCompass AI — Final-Year Major Project

CareerCompass is an AI-assisted career planning platform for students and early-career professionals. It combines resume intelligence, career-role matching, job-description comparison, skill-gap analysis, learning roadmaps, interview practice and contextual career guidance. Its Agentic Career Lab uses a LangGraph supervisor to coordinate specialist agents that execute tools and exchange structured state.

## Technology
Python 3.10+, Streamlit, LangGraph, SQLite, Google Gemini API (optional), pypdf, pandas and ReportLab.

## Features implemented
- User registration and sign-in with salted PBKDF2-SHA256 password hashes.
- User-specific profile, resume analysis history, roadmap tasks, interview practice and chat history.
- PDF text extraction with graceful handling of scanned/image-only PDFs.
- Resume skill detection and optional Gemini-assisted structured analysis.
- Career-role catalogue with weighted, explainable skill-overlap recommendations.
- Career interest questionnaire.
- Job description vs profile matching.
- Skill gap analysis.
- Persisted multi-phase learning roadmaps and task completion.
- Role/category/difficulty-based interview question generation.
- Interview answer feedback (Gemini-assisted or transparent local checklist fallback).
- Career advisor (Gemini optional).
- Downloadable PDF resume analysis report.
- Light, restrained Streamlit interface with a consistent visual system.
- **Agentic Career Lab:** supervisor/orchestrator plus resume, career guidance, skill-gap, learning planner, resource and interview agents.
- LangGraph conditional routing, shared typed state, real Python tool execution, execution trace and step/recursion limits.

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```
On Windows PowerShell use `Copy-Item .env.example .env` instead of `cp`.

## Agentic AI workflow
Open **Agentic Career Lab** in the sidebar and upload a text-based PDF resume. The Supervisor routes work to specialist agents in sequence. Agents call executable tools, update shared state and return control to the Supervisor. Outputs include career recommendations, role-specific skill gaps, a phased learning plan, curated resources and a readable execution trace. See `docs/agentic_ai_design.md` for architecture and viva preparation.

## Optional Gemini setup
Add a Gemini API key to `.env`:
```env
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-2.5-flash
```
Without a key, the system continues with deterministic local skill matching, fallback roadmaps, practice questions and checklist feedback. Local fallback output is not represented as AI-generated output.

## Run tests
```bash
pytest -q
```

## Database
SQLite database is created automatically at first run. Set `CAREERCOMPASS_DB` to change its path. Current schema includes users, profiles, analyses, roadmaps, roadmap_tasks, interview_sessions and chat_history. Foreign keys and indexes are enabled.

## Privacy
Account/profile/history data are stored locally in SQLite. Uploaded PDF bytes are processed in memory and are not saved as resume files by the application. If Gemini is configured, relevant extracted resume text and profile context are sent to Google's Gemini API. Review provider policies before uploading sensitive personal information.

## Limitations
- Scanned PDFs require OCR, which is not included.
- Job-description comparison currently uses a curated skill catalogue and keyword detection. It is not an ATS simulator.
- Skill alignment is an explainable estimate, not hiring probability or aptitude measurement.
- Manual skill proficiency values are stored per user in SQLite.
- Local SQLite persistence may not be durable on ephemeral cloud hosting. Use persistent storage or a managed database for production deployment.
- Admin dashboards, live job feeds, resume version comparison and automated external resource validation are future extensions.

## Project structure
```text
CareerCompass_AI_Major_Project/
├── app.py
├── core/
│   ├── agents.py       # LangGraph multi-agent orchestration
│   ├── db.py
│   ├── engine.py
│   └── reports.py
├── docs/
│   ├── agentic_ai_design.md
│   ├── architecture.md
│   ├── database_design.md
│   ├── diagrams.md
│   ├── testing.md
│   └── viva_questions.md
├── tests/
│   ├── conftest.py
│   ├── test_db.py
│   └── test_engine.py
├── .streamlit/config.toml
├── .env.example
├── .gitignore
└── requirements.txt
```
