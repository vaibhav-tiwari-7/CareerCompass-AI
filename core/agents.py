"""LangGraph-based multi-agent career workflow.

Each specialist is a graph node with a narrow responsibility. The supervisor
routes work through a shared state and can request a review/retry. Tools are
ordinary Python functions called by agents (not pretend tool-call text).
"""
from __future__ import annotations
from typing import TypedDict, Any, Literal
from langgraph.graph import StateGraph, START, END
from core.engine import (
    analyze_resume, recommend_roles, skill_gap, build_roadmap,
    resources_for_skills, generate_questions, evaluate_answer,
)

class CareerState(TypedDict, total=False):
    task: str
    resume_text: str
    profile: dict
    analysis: dict
    target_role: str
    duration: str
    hours_per_week: int
    level: str
    question: str
    answer: str
    answer_points: str
    skills: list[str]
    roles: list[dict]
    gaps: dict
    roadmap: list[dict]
    resources: list[dict]
    interview_questions: list[dict]
    interview_feedback: dict
    messages: list[dict]
    next_agent: str
    completed: list[str]
    steps: int
    review: str
    error: str

AGENTS = {
    "resume": "Resume Analyzer Agent",
    "career": "Career Guidance Agent",
    "gap": "Skill Gap Agent",
    "planner": "Learning Planner Agent",
    "resources": "Resource Research Agent",
    "interview": "Interview Coach Agent",
}

# Tool functions: deterministic, inspectable operations agents can execute.
def tool_extract_skills(resume_text: str) -> list[str]:
    from core.engine import detect_skills
    return detect_skills(resume_text)

def tool_role_catalog(skills: list[str], profile: dict) -> list[dict]:
    return recommend_roles(skills, profile)

def tool_skill_gap(role: str, skills: list[str]) -> dict:
    return skill_gap(role, skills)

def tool_build_roadmap(role: str, analysis: dict, duration: str, hours: int, level: str) -> list[dict]:
    return build_roadmap(role, analysis, duration, hours, level)

def tool_find_resources(skills: list[str]) -> list[dict]:
    return resources_for_skills(skills)

def tool_make_interview(role: str, analysis: dict) -> list[dict]:
    return generate_questions(role, "Mixed", "Beginner", analysis)

def _log(state: CareerState, agent: str, action: str, result: str) -> list[dict]:
    return (state.get("messages") or []) + [{"agent": AGENTS[agent], "action": action, "result": result}]

def supervisor(state: CareerState) -> dict:
    task = state.get("task", "full_analysis")
    completed = list(state.get("completed", []))
    plans = {
        "full_analysis": ["resume", "career", "gap", "planner", "resources"],
        "resume_review": ["resume"], "career_recommendation": ["resume", "career"],
        "skill_gap": ["resume", "career", "gap"],
        "learning_plan": ["resume", "career", "gap", "planner", "resources"],
        "interview_prep": ["resume", "interview"],
    }
    sequence = plans.get(task, plans["full_analysis"])
    next_agent = next((name for name in sequence if name not in completed), "done")
    steps = state.get("steps", 0) + 1
    # A hard cap prevents accidental infinite routing if a future node is changed.
    if steps > 12:
        return {"next_agent": "done", "steps": steps, "error": "Workflow stopped by the safety step limit.",
                "messages": _log(state, "resume", "Supervisor safety check", "Step limit reached.")}
    return {"next_agent": next_agent, "steps": steps,
            "messages": _log(state, "resume", "Plan / route", f"Supervisor selected: {AGENTS.get(next_agent, 'Workflow complete')}.")}

def resume_agent(state: CareerState) -> dict:
    text = state.get("resume_text", "")
    result = analyze_resume(text, state.get("target_role", ""), state.get("level", "Student / Fresher"))
    return {"analysis": result, "skills": result.get("skills", []), "completed": state.get("completed", []) + ["resume"],
            "messages": _log(state, "resume", "Resume analysis tool", f"Extracted {len(result.get('skills', []))} skills and prepared a structured profile.")}

def career_agent(state: CareerState) -> dict:
    roles = tool_role_catalog(state.get("skills", []), state.get("profile", {}))
    return {"roles": roles, "completed": state.get("completed", []) + ["career"],
            "messages": _log(state, "career", "Career catalogue tool", f"Compared the profile with {len(roles)} career paths.")}

def gap_agent(state: CareerState) -> dict:
    role = state.get("target_role") or ((state.get("roles") or [{}])[0].get("title", "Backend Developer"))
    gaps = tool_skill_gap(role, state.get("skills", []))
    return {"target_role": role, "gaps": gaps, "completed": state.get("completed", []) + ["gap"],
            "messages": _log(state, "gap", "Skill-gap analysis tool", f"Found {len(gaps.get('missing', []))} priority gaps for {role}.")}

def planner_agent(state: CareerState) -> dict:
    role = state.get("target_role") or "Backend Developer"
    analysis = state.get("analysis") or {"skills": state.get("skills", []), "missing_skills": (state.get("gaps") or {}).get("missing", [])}
    roadmap = tool_build_roadmap(role, analysis, state.get("duration", "8 weeks"), int(state.get("hours_per_week", 8)), state.get("level", "Beginner"))
    return {"roadmap": roadmap, "completed": state.get("completed", []) + ["planner"],
            "messages": _log(state, "planner", "Roadmap generation tool", f"Created a {len(roadmap)}-phase learning plan.")}

def resource_agent(state: CareerState) -> dict:
    missing = (state.get("gaps") or {}).get("missing", [])
    resources = tool_find_resources(missing)
    return {"resources": resources, "completed": state.get("completed", []) + ["resources"],
            "messages": _log(state, "resources", "Curated resource lookup tool", f"Found {len(resources)} curated learning links for identified gaps.")}

def interview_agent(state: CareerState) -> dict:
    analysis = state.get("analysis") or {"skills": state.get("skills", [])}
    if state.get("answer"):
        feedback = evaluate_answer(state.get("question", ""), state.get("answer", ""), state.get("answer_points", ""))
        return {"interview_feedback": feedback, "completed": state.get("completed", []) + ["interview"],
                "messages": _log(state, "interview", "Answer evaluation tool", "Reviewed the submitted practice answer.")}
    questions = tool_make_interview(state.get("target_role", "Backend Developer"), analysis)
    return {"interview_questions": questions, "completed": state.get("completed", []) + ["interview"],
            "messages": _log(state, "interview", "Question generation tool", f"Prepared {len(questions)} practice questions.")}

def route(state: CareerState) -> Literal["resume", "career", "gap", "planner", "resources", "interview", "done"]:
    return state.get("next_agent", "done")

def build_career_graph():
    graph = StateGraph(CareerState)
    graph.add_node("supervisor", supervisor)
    graph.add_node("resume", resume_agent)
    graph.add_node("career", career_agent)
    graph.add_node("gap", gap_agent)
    graph.add_node("planner", planner_agent)
    graph.add_node("resources", resource_agent)
    graph.add_node("interview", interview_agent)
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges("supervisor", route, {
        "resume": "resume", "career": "career", "gap": "gap", "planner": "planner",
        "resources": "resources", "interview": "interview", "done": END,
    })
    for node in ("resume", "career", "gap", "planner", "resources", "interview"):
        graph.add_edge(node, "supervisor")
    return graph.compile()

CAREER_GRAPH = build_career_graph()

def run_career_workflow(**inputs: Any) -> CareerState:
    """Run a complete routed workflow and return its shared state + audit trail."""
    initial: CareerState = {"task": "full_analysis", "profile": {}, "duration": "8 weeks",
                            "hours_per_week": 8, "level": "Beginner", "completed": [],
                            "messages": [], "steps": 0, **inputs}
    return CAREER_GRAPH.invoke(initial, config={"recursion_limit": 30})
