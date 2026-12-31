# Agentic AI Assignment — Viva Preparation

## 1. What is the project?
CareerCompass AI is a multi-agent career intelligence system. It analyses a student's resume and coordinates specialist agents to recommend career directions, identify skill gaps, prepare a learning roadmap and find learning resources.

## 2. Why is it Agentic AI?
The system has a supervisor that decides which specialist should act next. Agents execute tools, update a shared state and return control to the supervisor. The workflow is routed and coordinated rather than being one fixed prompt that produces one answer.

## 3. What is an AI agent in this project?
An agent is a specialised graph node with a defined responsibility, access to relevant tools and the ability to update the shared workflow state. For example, the Skill Gap Agent calls the skill-gap tool and writes its findings into the state.

## 4. What is the role of LangGraph?
LangGraph defines the state graph, nodes, edges and conditional routing. It lets the Supervisor route tasks to specialist agents and receive their results through a shared state.

## 5. What is the Supervisor Agent?
It reads the requested workflow and completed-agent list, selects the next specialist, and ends the graph when all requested work is complete. A step cap and graph recursion limit protect against endless routing.

## 6. Which agents are present?
- Resume Analyzer Agent — extracts resume information and skills.
- Career Guidance Agent — ranks career roles against the detected profile.
- Skill Gap Agent — identifies missing core skills for the target role.
- Learning Planner Agent — creates a phased learning plan.
- Resource Research Agent — maps missing skills to curated learning links.
- Interview Coach Agent — generates questions and evaluates practice answers.

## 7. What are tools?
Tools are executable functions that let agents perform actions. Examples include PDF extraction, skill detection, role recommendation, skill-gap calculation, roadmap generation and resource lookup.

## 8. What is shared state?
Shared state is the structured `CareerState` object. It carries the task, profile, skills, recommendations, gaps, roadmap, resources, completed agents and execution trace between nodes.

## 9. What happens if the Gemini API key is not configured?
The application uses deterministic local fallbacks for skill matching, role recommendations, roadmaps, questions and checklist-based feedback. It does not label these fallback outputs as LLM-generated.

## 10. What is the difference between an ordinary chatbot and this system?
A basic chatbot mainly responds to a user message. This system routes a multi-step task, invokes executable tools, shares intermediate results between specialised agents and records the workflow trace.

## 11. What are the limitations?
Resume parsing supports selectable-text PDFs, not scanned-image OCR. Role matching is an estimate based on a curated skill catalogue. Resource links are curated and not live-verified. The system is a student prototype, not an autonomous hiring decision-maker.

## 12. What can be improved in future?
Add authenticated external job-search tools, verified live resource retrieval, human approval checkpoints, stronger evaluation datasets, durable LangGraph checkpointing, agent-level retry policies and richer audit logs.

## 13. How do you run the agent workflow?
Install dependencies using `pip install -r requirements.txt`, configure the optional Gemini key in `.env`, start the app with `streamlit run app.py`, open Agentic Career Lab, upload a resume and run the coordinated workflow.
