from core.engine import detect_skills,recommend_roles,match_job_description,skill_gap,build_roadmap,generate_questions,evaluate_answer

def test_detect_skills():
    assert "python" in detect_skills("I use Python, SQL and Django.")

def test_recommend_roles_explainable():
    roles=recommend_roles(["python","sql","git"])
    assert roles
    assert "score" in roles[0] and "strengths" in roles[0] and "gaps" in roles[0]

def test_job_match():
    result=match_job_description("Need Python, SQL, Docker and REST API experience.",{"skills":["python","sql"]})
    assert "python" in result["matched"]
    assert "docker" in result["missing"]

def test_skill_gap():
    gap=skill_gap("Backend Developer",["python","sql"])
    assert gap["coverage"]>0
    assert "rest api" in gap["missing"]

def test_fallback_roadmap_and_questions():
    roadmap=build_roadmap("Backend Developer",{"skills":["python"]})
    assert len(roadmap)>=3
    questions=generate_questions("Backend Developer","Mixed","Beginner",{"skills":["python"]})
    assert questions and "question" in questions[0]

def test_answer_feedback():
    feedback=evaluate_answer("What is SQL?","SQL is a query language.","Definition, example, database")
    assert "feedback" in feedback


def test_resource_links_are_returned_for_supported_skills():
    from core.engine import resources_for_skills
    links=resources_for_skills(["python"])
    assert links and links[0]["url"].startswith("https://")
