# Agentic AI Design — CareerCompass AI

## Problem statement
Students often receive disconnected resume feedback, role suggestions, skill-gap lists and learning resources. CareerCompass AI coordinates specialist agents to turn these inputs into a traceable career action plan.

## Why this is an Agentic AI system
This implementation is more than a collection of prompts. A Supervisor node selects the next specialist based on a workflow plan. Specialist nodes execute scoped Python tools, write structured results to a shared graph state, and return control to the Supervisor. The Supervisor routes the next task until the workflow is complete. A hard step limit and LangGraph recursion limit prevent runaway execution. The execution trace records routing and tool activity.

## Agents
| Agent | Responsibility | Tools / actions |
|---|---|---|
| Supervisor / Orchestrator | Plans and routes the workflow; checks completion | Selects next node from task plan; enforces step cap |
| Resume Analyzer | Extracts evidence-backed profile information | PDF text extraction, skill detection, optional Gemini analysis |
| Career Guidance | Compares the profile with career paths | Role catalogue scoring and interest alignment |
| Skill Gap | Compares current skills with role requirements | Required-skill coverage and missing-skill analysis |
| Learning Planner | Turns gaps into a phased study plan | Roadmap generator with duration and weekly hours |
| Resource Research | Maps identified gaps to curated resources | Curated learning-resource lookup |
| Interview Coach | Creates role-specific practice and reviews answers | Question generation and answer checklist / optional LLM feedback |

## Orchestration flow
```mermaid
graph TD
    A([Start]) --> B[Supervisor: inspect task and completed agents]
    B -->|Resume needed| C[Resume Analyzer]
    B -->|Career recommendation needed| D[Career Guidance]
    B -->|Gap analysis needed| E[Skill Gap]
    B -->|Plan needed| F[Learning Planner]
    B -->|Resources needed| G[Resource Research]
    B -->|Interview needed| H[Interview Coach]
    C --> B
    D --> B
    E --> B
    F --> B
    G --> B
    H --> B
    B -->|All requested work complete| I([End])
```

## Shared state
The LangGraph `CareerState` passes task intent, resume text, profile, extracted skills, role recommendations, gaps, roadmap, resources, interview outputs, completed-agent names, supervisor routing decision, step count and an execution trace. Nodes return partial state updates; the graph merges them into the shared state.

## Tool use
Agents call actual Python functions: `detect_skills`, `recommend_roles`, `skill_gap`, `build_roadmap`, `resources_for_skills`, `generate_questions`, and `evaluate_answer`. These are executable operations, not merely tool names printed in an LLM response. Resume parsing is performed by the existing PDF extraction utility. Gemini is optional and used by existing engine functions for language reasoning; local deterministic fallbacks are clearly identified.

## Safety and reliability
- The resume agent is instructed by the existing analysis prompt to report only facts supported by resume text.
- Career alignment is an estimate, not a hiring probability.
- Resource links are curated starting points and are not represented as live-verified.
- A graph step cap and LangGraph recursion limit stop runaway loops.
- Resume text may be sent to Gemini if an API key is configured; users should avoid uploading sensitive information unless comfortable with the provider's policies.
- The system is a student assignment prototype, not an autonomous employment decision-maker.

## Run
Install requirements, configure `.env` optionally, then run `streamlit run app.py`. Open **Agentic Career Lab**, upload a text-based PDF resume, choose a target role (or leave it blank), and run the coordinated workflow. The page shows the shared outputs and the agent execution trace.
