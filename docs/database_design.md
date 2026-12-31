# Database Design

## Tables
- `users`: account identity, email, salted password hash and creation timestamp.
- `profiles`: education, graduation year, target role and interests; one-to-one with users.
- `analyses`: uploaded filename, target role, timestamp and serialized analysis; many-to-one with users.
- `roadmaps`: target role, duration, timestamp and phase metadata; many-to-one with users.
- `roadmap_tasks`: individual task and completion state; many-to-one with roadmaps.
- `interview_sessions`: role, question, answer, feedback and timestamp; many-to-one with users.
- `chat_history`: user/assistant messages and timestamp; many-to-one with users.

Foreign-key cascades remove user-owned data when an account is deleted. Queries that read or update user-owned records include the authenticated user ID.
