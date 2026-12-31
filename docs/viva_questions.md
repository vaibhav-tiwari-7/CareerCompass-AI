# Suggested Viva Questions and Answers

1. **What problem does CareerCompass solve?**  
   It helps students interpret their current skills, compare them with career-role requirements, identify learning gaps and organize career preparation.

2. **Why did you choose Streamlit?**  
   Streamlit enables a Python-first interactive application and allows the project to focus on data processing and recommendation logic without building a separate frontend/backend stack.

3. **How is resume text extracted?**  
   The pypdf library reads selectable text from PDF pages. Scanned PDFs need OCR, which is outside the current implementation.

4. **How are career recommendations calculated?**  
   The current engine compares detected skills against curated required and optional role skills. The score is explainable profile alignment, not a hiring probability.

5. **What is the role of Gemini?**  
   Gemini optionally generates structured resume analysis, roadmaps, interview questions, feedback and contextual career guidance. The app retains local fallback behavior when the API is unavailable.

6. **Why use SQLite?**  
   SQLite is lightweight, relational and suitable for a local academic prototype. A production multi-user deployment may require a managed database.

7. **How are passwords stored?**  
   Passwords are processed using PBKDF2-HMAC-SHA256 with a unique random salt. Plaintext passwords are not stored.

8. **How is user data isolated?**  
   User-owned records are queried and updated with the authenticated user ID and relational foreign keys.

9. **What are the limitations?**  
   Resume parsing requires selectable PDF text; job matching is catalogue-based; recommendations depend on profile quality; Gemini output can be inaccurate.

10. **What could be added next?**  
    OCR, persistent proficiency history, resume version comparison, validated learning resources, live job-feed integration and deployment with durable managed storage.
