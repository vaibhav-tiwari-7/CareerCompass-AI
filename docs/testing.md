# Testing Plan

Automated tests cover:
- Account creation, duplicate email handling, password verification.
- Profile persistence and user-specific records.
- Resume skill detection.
- Career recommendation ordering and transparent score output.
- Job description matching.
- Skill gap calculations.
- Roadmap fallback generation.
- Interview question fallback and answer checklist.
- Roadmap task persistence and ownership checks.

Run with `pytest -q`.

Manual smoke test:
1. Register a new user.
2. Sign in.
3. Save education and target-role details.
4. Upload a text-based PDF resume.
5. Review skills and career matches.
6. Paste a job description and compare.
7. Generate a roadmap and mark a task complete.
8. Sign out and sign back in; verify task state persists.
9. Generate interview questions and save a practice answer.
10. Download the PDF analysis report.
