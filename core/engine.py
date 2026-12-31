import io, os, re, json
from pypdf import PdfReader

ROLE_CATALOG={
"Python Developer":{"required":["python","sql","git","rest api","oop"],"optional":["django","flask","docker"],"interest":["Building applications","AI and automation"],"projects":["REST API for task management","Automated file organizer"],"responsibilities":["Build and maintain Python applications","Write tests and integrate databases"]},
"Java Developer":{"required":["java","oop","sql","git","rest api"],"optional":["spring boot","maven","docker"],"interest":["Building applications"],"projects":["Spring Boot CRUD API","Library management service"],"responsibilities":["Develop Java services","Maintain application reliability"]},
"Backend Developer":{"required":["python","java","sql","rest api","git","database"],"optional":["docker","redis","authentication"],"interest":["Building applications","Cloud infrastructure"],"projects":["Authentication-enabled REST API","Inventory management backend"],"responsibilities":["Design APIs","Implement business logic and data access"]},
"Frontend Developer":{"required":["html","css","javascript","react","git"],"optional":["typescript","accessibility","testing"],"interest":["Building applications","Design and user experience"],"projects":["Responsive portfolio","Accessible dashboard"],"responsibilities":["Build user interfaces","Ensure responsive and accessible experiences"]},
"Full Stack Developer":{"required":["html","css","javascript","sql","rest api","git"],"optional":["react","node.js","python","docker"],"interest":["Building applications"],"projects":["Full-stack event booking app","Personal finance tracker"],"responsibilities":["Build frontend and backend features","Integrate APIs and databases"]},
"Data Analyst":{"required":["sql","excel","python","data analysis"],"optional":["pandas","power bi","tableau","statistics"],"interest":["Working with data","Solving analytical problems"],"projects":["Exploratory sales analysis","Interactive business dashboard"],"responsibilities":["Analyze datasets","Communicate findings with visualizations"]},
"Data Scientist":{"required":["python","statistics","sql","pandas","machine learning"],"optional":["numpy","scikit-learn","visualization"],"interest":["Working with data","Researching and experimenting"],"projects":["Customer churn analysis","Predictive modelling study"],"responsibilities":["Explore data","Build and evaluate statistical models"]},
"Machine Learning Engineer":{"required":["python","machine learning","numpy","pandas","scikit-learn"],"optional":["deep learning","pytorch","tensorflow","docker"],"interest":["AI and automation","Researching and experimenting"],"projects":["Text classification pipeline","Model inference API"],"responsibilities":["Train and evaluate models","Integrate models into applications"]},
"AI Engineer":{"required":["python","machine learning","api","prompt engineering"],"optional":["llm","rag","vector database","evaluation"],"interest":["AI and automation","Building applications"],"projects":["Retrieval augmented assistant","Document question-answering app"],"responsibilities":["Build AI-powered features","Evaluate output quality and reliability"]},
"Cloud Engineer":{"required":["linux","networking","cloud","git"],"optional":["aws","azure","gcp","docker","security"],"interest":["Cloud infrastructure"],"projects":["Cloud-hosted web application","Automated backup workflow"],"responsibilities":["Operate cloud infrastructure","Monitor reliability and access"]},
"DevOps Engineer":{"required":["linux","git","docker","ci/cd","networking"],"optional":["kubernetes","cloud","monitoring","scripting"],"interest":["Cloud infrastructure","Building applications"],"projects":["CI/CD pipeline","Containerized web service"],"responsibilities":["Automate delivery","Improve deployment reliability"]},
"Cybersecurity Analyst":{"required":["networking","linux","security","risk analysis"],"optional":["siem","incident response","python"],"interest":["Security and investigation"],"projects":["Log analysis lab","Security awareness assessment"],"responsibilities":["Monitor security events","Document and investigate risks"]},
"Database Administrator":{"required":["sql","database","backup","performance"],"optional":["postgresql","mysql","security","linux"],"interest":["Working with data","Cloud infrastructure"],"projects":["Database backup and restore lab","Query optimization study"],"responsibilities":["Maintain database availability","Manage backup and performance"]},
"Software Tester":{"required":["testing","test cases","bug reporting","sd lc"],"optional":["python","selenium","api testing","sql"],"interest":["Solving analytical problems","Building applications"],"projects":["API test suite","Web application test plan"],"responsibilities":["Design and execute tests","Report defects clearly"]},
"Business Analyst":{"required":["communication","requirements","excel","documentation"],"optional":["sql","process mapping","power bi"],"interest":["Business and analysis","Planning and communicating"],"projects":["Requirements case study","Process improvement report"],"responsibilities":["Gather requirements","Translate business needs into clear specifications"]}
}
SKILLS=sorted({s for r in ROLE_CATALOG.values() for s in r["required"]+r["optional"]}|{"c","c++","javascript","django","flask","streamlit","mongodb","postgresql","mysql","aws","azure","gcp","html","css","react","node.js","oop","data structures","algorithms","communication","leadership","pandas","numpy","tensorflow","pytorch","nlp","github","excel","power bi","tableau","rest api","spring boot","maven","kubernetes","redis","typescript","statistics","deep learning","prompt engineering","llm","rag","vector database","networking","security","risk analysis","siem","incident response","backup","performance","testing","test cases","bug reporting","ci/cd","monitoring","requirements","documentation","process mapping","api testing","selenium","accessibility","authentication"})

def extract_pdf(file):
    reader=PdfReader(io.BytesIO(file.getvalue()))
    if len(reader.pages)>30: raise ValueError("Please upload a resume with 30 pages or fewer.")
    text="\n".join(p.extract_text() or "" for p in reader.pages)
    if not text.strip(): raise ValueError("No selectable text was found. This may be a scanned PDF; OCR is not enabled in this version.")
    return text[:35000]

def ai(prompt):
    key=os.getenv("GEMINI_API_KEY")
    if not key: return None
    try:
        from google import genai
        client=genai.Client(api_key=key)
        return client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),contents=prompt).text
    except Exception: return None

def parse_json(raw):
    if not raw: return None
    raw=raw.strip().replace("```json","").replace("```","")
    try: return json.loads(raw)
    except Exception:
        for a,b in [("{","}"),("[","]")]:
            i,j=raw.find(a),raw.rfind(b)
            if i>=0 and j>i:
                try: return json.loads(raw[i:j+1])
                except Exception: pass
    return None

def detect_skills(text):
    low=text.lower()
    return [s for s in SKILLS if re.search(r"(?<![a-z0-9+#])"+re.escape(s)+r"(?![a-z0-9+#])",low)]

def analyze_resume(text,target="",level="Student / Fresher"):
    prompt=f"""Analyze this resume carefully for {level}. Target role: {target or 'recommend relevant roles'}.
Return ONLY JSON object with summary, skills (array), missing_skills (array), readiness, education, experience_summary, projects (array of strings), certifications (array of strings), resume_tips (array).
Only report facts supported by resume text. Never infer or invent experience, certifications or achievements.
Resume:\n{text[:22000]}"""
    data=parse_json(ai(prompt))
    skills=data.get("skills",[]) if isinstance(data,dict) else detect_skills(text)
    skills=sorted({str(s).lower() for s in skills})
    if isinstance(data,dict):
        data.setdefault("summary","Resume extracted. Review detected information for accuracy.")
        data.setdefault("missing_skills",[])
        data.setdefault("readiness","Initial profile")
        data.setdefault("resume_tips",["Use clear project descriptions and explain your contribution.","Add measurable outcomes only where you can verify them."])
        data.setdefault("education","")
        data.setdefault("projects",[])
        data.setdefault("certifications",[])
        data["skills"]=skills
        return data
    return {"summary":"Your resume text was extracted and compared with a starter skill catalogue. Recommendations are preliminary and should be checked against actual role requirements.","skills":skills,"missing_skills":[],"readiness":"Initial profile","education":"","experience_summary":"","projects":[],"certifications":[],"resume_tips":["Add concise project summaries with your individual contribution.","Use consistent section headings and dates.","Include measurable outcomes only when supported by evidence.","Tailor the skills section to each role without adding skills you do not have."]}

def recommend_roles(skills,profile=None,education=""):
    profile=profile or {}
    have=set(s.lower() for s in skills)
    interests=set(x.strip() for x in profile.get("interests","").split(",") if x.strip())
    out=[]
    for title,meta in ROLE_CATALOG.items():
        req=meta["required"]
        strengths=[s for s in req if s in have]
        gaps=[s for s in req if s not in have]
        base=len(strengths)/max(1,len(req))*80
        optional=min(10,len([s for s in meta["optional"] if s in have])*2)
        interest_bonus=10 if interests.intersection(meta["interest"]) else 0
        score=round(min(100,base+optional+interest_bonus))
        out.append({"title":title,"score":score,"match":f"{score}% profile alignment","strengths":strengths,"gaps":gaps,"reason":f"{len(strengths)} of {len(req)} core skills were detected in your profile. Interest alignment is included only when preferences overlap. This score is an estimate, not a hiring probability.","projects":meta["projects"],"responsibilities":meta["responsibilities"]})
    return sorted(out,key=lambda x:x["score"],reverse=True)[:8]

def match_job_description(jd,analysis):
    req=detect_skills(jd)
    # Remove very generic soft terms to focus the initial technical comparison.
    have=set(s.lower() for s in analysis.get("skills",[]))
    matched=[s for s in req if s in have]
    missing=[s for s in req if s not in have]
    score=round(100*len(matched)/max(1,len(req)))
    suggestions=[f"Build or document practical evidence for {s}." for s in missing[:6]]
    if not req: suggestions=["The description did not contain skills from the current catalogue. Review its responsibilities manually and update the skill catalogue if needed."]
    return {"score":score,"matched":matched,"missing":missing,"suggestions":suggestions}

def skill_gap(role,skills):
    meta=ROLE_CATALOG.get(role,ROLE_CATALOG["Backend Developer"])
    have=set(s.lower() for s in skills)
    required=meta["required"]
    available=[s for s in required if s in have]
    missing=[s for s in required if s not in have]
    return {"required":required,"available":available,"missing":missing,"coverage":round(100*len(available)/max(1,len(required)))}

def build_roadmap(role,analysis,duration="8 weeks",hours=8,level="Beginner"):
    prompt=f"""Create a practical student learning roadmap for {role}, {duration}, {hours} study hours per week, level {level}.
Existing skills: {analysis.get('skills',[])}. Gaps: {analysis.get('missing_skills',[])}.
Return ONLY JSON array of 3-4 objects with phase,duration,goal,tasks (3-5 strings),project.
Be realistic and specific. Do not guarantee employment."""
    data=parse_json(ai(prompt))
    if isinstance(data,list) and data: return data
    weeks=int(duration.split()[0])
    chunks=max(1,weeks//4)
    meta=ROLE_CATALOG.get(role,ROLE_CATALOG["Backend Developer"])
    return [
    {"phase":"01 · Foundations","duration":f"Weeks 1–{chunks}","goal":f"Establish core foundations for {role}.","tasks":["Review relevant programming and problem-solving fundamentals","Study the role's core concepts and terminology","Read 4–5 entry-level job descriptions and note recurring requirements"],"project":f"A small fundamentals exercise related to {role}."},
    {"phase":"02 · Core tools","duration":f"Weeks {chunks+1}–{chunks*2}","goal":"Practice the tools and skills expected in entry-level work.","tasks":[f"Study priority skills: {', '.join(meta['required'][:4])}","Complete guided exercises and document what you learn","Practice explaining technical decisions in simple language"],"project":meta["projects"][0]},
    {"phase":"03 · Portfolio","duration":f"Weeks {chunks*2+1}–{chunks*3}","goal":"Demonstrate applied ability through a complete project.","tasks":["Build an end-to-end project with a clear scope","Add validation, error handling and basic tests","Write a README with setup steps and screenshots"],"project":meta["projects"][1]},
    {"phase":"04 · Job readiness","duration":f"Weeks {chunks*3+1}–{weeks}","goal":"Prepare evidence of skills and practice explaining your work.","tasks":["Practice role-specific interview questions","Refine resume using verifiable project outcomes","Prepare a concise project demonstration","Apply to suitable internships and entry-level roles"],"project":"A polished repository and a 3-minute project walkthrough."}]

def generate_questions(role,category,difficulty,analysis):
    prompt=f"""Generate 6 {difficulty} interview questions for {role}, category {category}. Candidate skills: {analysis.get('skills',[])}.
Return ONLY JSON array objects with question,answer_points,category. Suitable for students. Avoid assuming experience not present."""
    data=parse_json(ai(prompt))
    if isinstance(data,list) and data: return data
    basics=[
    ("Explain the main responsibilities of a "+role+".","Define the role, common tasks, tools and one practical example.","Role fundamentals"),
    ("Walk me through a project you have worked on.","Explain problem, your contribution, tools, challenge, result and improvement.","Project"),
    ("How do you approach debugging an unfamiliar issue?","Reproduce, isolate, inspect logs, test a hypothesis, fix and verify.","Problem solving"),
    ("Explain one core concept relevant to "+role+".","Give a correct definition, simple example, use case and limitation.","Technical"),
    ("How would you learn a technology you have never used?","Start with fundamentals, official docs, small exercises and a scoped project.","Behavioral"),
    ("What would you improve in your most recent project?","Identify a real limitation and propose a technically justified improvement.","Project")]
    return [{"question":q,"answer_points":a,"category":c} for q,a,c in basics]

def evaluate_answer(question,answer,expected):
    prompt=f"""Review this student interview practice answer. Question: {question}
Expected answer checklist: {expected}
Student answer: {answer}
Return ONLY JSON object with feedback (constructive paragraph), missing_concepts (array), improvement_tip.
Do not give a definitive score or judge employability."""
    data=parse_json(ai(prompt))
    if isinstance(data,dict): return data
    terms=[x.strip(".,:;()").lower() for x in re.split(r"[,;]",expected) if len(x.strip())>3]
    missing=[x for x in terms if x.lower() not in answer.lower()]
    return {"feedback":"Review your answer for clarity, correctness and a concrete example. The local fallback can only compare text against the answer checklist; it cannot assess technical correctness.","missing_concepts":missing[:5],"improvement_tip":"Structure the answer as definition, explanation, example and practical use."}

def advisor_response(question,profile,analysis):
    prompt=f"""You are a realistic career advisor for students. Give specific and honest guidance. Do not guarantee jobs.
Profile: {profile}. Resume analysis: {analysis}.
Question: {question}
Use clear steps and mention uncertainty where appropriate."""
    return ai(prompt) or "A practical next step is to choose one target role, compare its requirements across several current job descriptions, and prioritize the most repeated skill gap. Build a small project that demonstrates the skill, document your contribution, and use the project to practice explaining technical decisions. Add a Gemini API key to enable profile-aware AI responses."

def career_assessment(interests,preference):
    ranked=[]
    for role,meta in ROLE_CATALOG.items():
        score=len(set(interests).intersection(meta["interest"]))
        if preference=="Building things" and "Building applications" in meta["interest"]: score+=1
        if preference=="Solving analytical problems" and "Solving analytical problems" in meta["interest"]: score+=1
        if preference=="Researching and experimenting" and "Researching and experimenting" in meta["interest"]: score+=1
        if preference=="Planning and communicating" and "Business and analysis" in meta["interest"]: score+=1
        if score: ranked.append((score,role,meta["responsibilities"][0]))
    return [{"role":r,"why":why} for _,r,why in sorted(ranked,reverse=True)[:5]]


LEARNING_RESOURCES = {
    "python": [("Python official tutorial","https://docs.python.org/3/tutorial/"),("freeCodeCamp Python","https://www.freecodecamp.org/learn/scientific-computing-with-python/")],
    "sql": [("SQLBolt interactive lessons","https://sqlbolt.com/"),("PostgreSQL tutorial","https://www.postgresql.org/docs/current/tutorial.html")],
    "javascript": [("MDN JavaScript Guide","https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"),("freeCodeCamp JavaScript","https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/")],
    "html": [("MDN HTML","https://developer.mozilla.org/en-US/docs/Web/HTML"),("W3Schools HTML","https://www.w3schools.com/html/")],
    "css": [("MDN CSS","https://developer.mozilla.org/en-US/docs/Web/CSS"),("freeCodeCamp Responsive Web Design","https://www.freecodecamp.org/learn/2022/responsive-web-design/")],
    "machine learning": [("Google Machine Learning Crash Course","https://developers.google.com/machine-learning/crash-course"),("Kaggle Learn","https://www.kaggle.com/learn")],
    "pandas": [("Pandas getting started","https://pandas.pydata.org/docs/getting_started/index.html"),("Kaggle Pandas","https://www.kaggle.com/learn/pandas")],
    "docker": [("Docker getting started","https://docs.docker.com/get-started/"),("Play with Docker","https://labs.play-with-docker.com/")],
    "git": [("Pro Git book","https://git-scm.com/book/en/v2"),("GitHub Skills","https://skills.github.com/")],
    "linux": [("Linux Journey","https://linuxjourney.com/"),("Ubuntu command line","https://ubuntu.com/tutorials/command-line-for-beginners")],
    "aws": [("AWS Skill Builder","https://skillbuilder.aws/"),("AWS getting started","https://aws.amazon.com/getting-started/")],
    "gcp": [("Google Cloud Skills Boost","https://www.cloudskillsboost.google/"),("Google Cloud docs","https://cloud.google.com/docs")],
    "react": [("React official docs","https://react.dev/learn"),("freeCodeCamp Front End Libraries","https://www.freecodecamp.org/learn/front-end-development-libraries/")],
    "java": [("Dev.java learning","https://dev.java/learn/"),("Oracle Java tutorials","https://docs.oracle.com/javase/tutorial/")],
    "networking": [("Cisco Networking Basics","https://skillsforall.com/course/networking-basics"),("Cloudflare learning center","https://www.cloudflare.com/learning/")],
    "security": [("OWASP Top 10","https://owasp.org/www-project-top-ten/"),("PortSwigger Web Security Academy","https://portswigger.net/web-security")],
    "statistics": [("Khan Academy Statistics","https://www.khanacademy.org/math/statistics-probability"),("OpenIntro Statistics","https://www.openintro.org/book/os/")]
}

def resources_for_skills(skills):
    results=[]
    for skill in skills:
        for title,url in LEARNING_RESOURCES.get(skill.lower(),[]):
            results.append({"skill":skill,"title":title,"url":url})
    return results
