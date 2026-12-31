# Architecture and UML Diagrams

## Component / data-flow diagram
```mermaid
flowchart TD
  U[Student] --> UI[Streamlit UI]
  UI --> AUTH[Authentication]
  UI --> RES[Resume Intelligence]
  UI --> CAREER[Career Explorer]
  UI --> JOB[Job Match]
  UI --> GAP[Skill Gap]
  UI --> ROAD[Learning Roadmap]
  UI --> INT[Interview Studio]
  UI --> CHAT[Career Advisor]
  AUTH --> DB[(SQLite)]
  RES --> PDF[pypdf]
  PDF --> ENG[Career Engine]
  CAREER --> ENG
  JOB --> ENG
  GAP --> ENG
  ROAD --> ENG
  INT --> ENG
  CHAT --> ENG
  ENG --> AI[Gemini API - optional]
  ENG --> LOCAL[Local fallback algorithms]
  UI --> REPORT[ReportLab PDF]
  ROAD --> DB
  INT --> DB
  CHAT --> DB
```

## Use-case diagram
```mermaid
flowchart LR
  Student((Student))
  Student --> A[Create account / sign in]
  Student --> B[Manage profile]
  Student --> C[Upload and analyze resume]
  Student --> D[Explore career paths]
  Student --> E[Match job description]
  Student --> F[Analyze skill gaps]
  Student --> G[Create and track roadmap]
  Student --> H[Practice interview]
  Student --> I[Ask career advisor]
  Student --> J[Download report]
```

## Roadmap sequence
```mermaid
sequenceDiagram
  actor Student
  participant UI as Streamlit UI
  participant Engine as Roadmap Engine
  participant AI as Gemini (optional)
  participant DB as SQLite
  Student->>UI: Select role, duration and availability
  UI->>Engine: Build roadmap request
  Engine->>AI: Request structured phases
  AI-->>Engine: Roadmap JSON (if configured)
  Engine-->>UI: Roadmap or local fallback
  UI->>DB: Save phases and tasks
  DB-->>UI: Roadmap ID
  UI-->>Student: Display saved roadmap
```

## Entity relationship diagram
```mermaid
erDiagram
  USERS ||--|| PROFILES : has
  USERS ||--o{ ANALYSES : uploads
  USERS ||--o{ ROADMAPS : creates
  ROADMAPS ||--o{ ROADMAP_TASKS : contains
  USERS ||--o{ INTERVIEW_SESSIONS : practices
  USERS ||--o{ CHAT_HISTORY : exchanges
```
