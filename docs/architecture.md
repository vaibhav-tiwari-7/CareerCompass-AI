# System Architecture

CareerCompass follows a layered Streamlit architecture.

- Presentation layer: Streamlit pages and session state.
- Application/business layer: resume analysis, career recommendation, job matching, roadmap generation and interview practice.
- AI service layer: optional Gemini integration with deterministic local fallbacks.
- Data layer: SQLite repositories and relational persistence.
- Reporting layer: ReportLab PDF export.

## Data flow
1. User registers or authenticates.
2. User uploads a text-based PDF.
3. pypdf extracts resume text.
4. The engine identifies skills and optionally requests structured Gemini analysis.
5. The recommendation engine compares profile skills with the role catalogue.
6. User explores career paths, job matches, gaps, roadmaps and interview practice.
7. User-specific history and task progress are stored in SQLite.
8. ReportLab generates a downloadable PDF report.
