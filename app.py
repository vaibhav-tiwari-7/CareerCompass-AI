import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from core.db import init_db, register_user, authenticate, get_profile, save_profile, save_analysis, list_analyses, save_roadmap, list_roadmaps, set_task_done, roadmap_progress, save_interview, list_interviews, save_chat, list_chat, save_skill_proficiency, get_skill_proficiency
from core.engine import extract_pdf, analyze_resume, recommend_roles, match_job_description, build_roadmap, generate_questions, evaluate_answer, advisor_response, skill_gap, career_assessment, resources_for_skills
from core.reports import analysis_pdf
from core.agents import run_career_workflow

load_dotenv()
st.set_page_config(page_title="CareerCompass", page_icon="🧭", layout="wide", initial_sidebar_state="expanded")
init_db()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#f6f7f9;color:#202632;}
[data-testid="stSidebar"] {background:#fff;border-right:1px solid #e6e8ed;}
[data-testid="stSidebar"] * {color:#273142;}
.block-container {max-width:1320px;padding-top:1.7rem;padding-bottom:3rem;}
h1,h2,h3 {font-family:'Manrope',sans-serif;letter-spacing:-.035em;color:#202632;}
h1 {font-size:2rem!important;font-weight:800!important;}
h2 {font-size:1.45rem!important;font-weight:700!important;}
h3 {font-size:1.08rem!important;font-weight:700!important;}
[data-testid="stMetric"] {background:#fff;border:1px solid #e6e8ed;border-radius:12px;padding:16px 18px;box-shadow:0 1px 2px rgba(20,30,50,.025);}
[data-testid="stMetricLabel"] {color:#697386;font-size:.82rem;}
[data-testid="stMetricValue"] {color:#202632;font-family:'Manrope',sans-serif;font-weight:700;}
div[data-testid="stForm"], div[data-testid="stExpander"] {background:#fff;border:1px solid #e6e8ed;border-radius:12px;}
.stButton>button[kind="primary"],.stFormSubmitButton>button {background:#285c4d;color:white;border:1px solid #285c4d;border-radius:8px;font-weight:600;}
.stButton>button {border-radius:8px;}
div[data-testid="stAlert"] {border-radius:10px;}
.cc-hero {background:#fff;border:1px solid #e6e8ed;border-radius:14px;padding:25px 28px;margin-bottom:20px;}
.cc-kicker {font-size:.75rem;letter-spacing:.11em;text-transform:uppercase;color:#547a6e;font-weight:700;}
.cc-hero h1 {margin:.35rem 0 .3rem;}
.cc-hero p {color:#687386;margin:0;max-width:780px;}
.cc-panel {background:#fff;border:1px solid #e6e8ed;border-radius:12px;padding:18px 20px;height:100%;}
.cc-muted {color:#697386;font-size:.9rem;}
.cc-pill {display:inline-block;padding:4px 9px;border-radius:99px;background:#eaf2ee;color:#285c4d;font-size:.76rem;font-weight:600;}
hr {border-color:#e6e8ed;}
</style>
""", unsafe_allow_html=True)

def hero(kicker, title, subtitle):
    st.markdown(f'<div class="cc-hero"><div class="cc-kicker">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def auth():
    hero("Career planning workspace", "CareerCompass", "A practical career development workspace for students and early-career professionals.")
    a,b=st.columns([1,1],gap="large")
    with a:
        st.subheader("Sign in")
        with st.form("login"):
            email=st.text_input("Email address")
            password=st.text_input("Password",type="password")
            ok=st.form_submit_button("Sign in",type="primary",use_container_width=True)
        if ok:
            user=authenticate(email.strip().lower(),password)
            if user:
                st.session_state.user=user; st.rerun()
            else: st.error("Email or password is incorrect.")
    with b:
        st.subheader("Create an account")
        with st.form("register"):
            name=st.text_input("Full name")
            email2=st.text_input("Email address",key="new_email")
            pw=st.text_input("Password (8+ characters)",type="password",key="new_pw")
            pw2=st.text_input("Confirm password",type="password")
            create=st.form_submit_button("Create account",use_container_width=True)
        if create:
            if not name.strip() or "@" not in email2 or len(pw)<8 or pw!=pw2:
                st.error("Enter valid details and matching passwords of at least 8 characters.")
            else:
                success,msg=register_user(name.strip(),email2.strip().lower(),pw)
                (st.success if success else st.error)(msg)

if "user" not in st.session_state:
    auth()
    st.stop()

user=st.session_state.user
uid=user["id"]
profile=get_profile(uid) or {}
if "analysis" not in st.session_state: st.session_state.analysis=None

with st.sidebar:
    st.markdown("## 🧭 CareerCompass")
    st.caption(f"Signed in as **{user['name']}**")
    page=st.radio("WORKSPACE",["Overview","Agentic Career Lab","Resume Intelligence","Career Explorer","Job Match","Skill Gap","Learning Roadmap","Interview Studio","Career Resources","Career Advisor","My Profile"])
    st.divider()
    st.caption("CareerCompass AI · Major Project")
    if st.button("Sign out",use_container_width=True):
        st.session_state.clear(); st.rerun()

analysis=st.session_state.analysis

if page=="Agentic Career Lab":
    hero("Multi-agent orchestration", "Agentic Career Lab", "A supervisor coordinates specialist agents that analyse your profile, call tools, share a common state and build a career action plan.")
    st.markdown("""<div class="cc-panel"><h3>How the agent workflow works</h3><p class="cc-muted">Supervisor → Resume Analyzer → Career Guidance → Skill Gap → Learning Planner → Resource Research → Supervisor review. Each specialist is a separate LangGraph node and records its tool action in the execution trace.</p></div>""", unsafe_allow_html=True)
    st.subheader("Run a coordinated agent workflow")
    uploaded=st.file_uploader("Upload your resume PDF",type=["pdf"],key="agent_resume")
    target=st.text_input("Target role (optional — leave blank for a recommendation)",value=profile.get("target_role", ""),key="agent_target")
    duration=st.selectbox("Roadmap duration",["4 weeks","8 weeks","12 weeks"],index=1,key="agent_duration")
    hours=st.slider("Study hours per week",2,30,8,key="agent_hours")
    if st.button("Run multi-agent career analysis",type="primary",disabled=uploaded is None):
        try:
            with st.spinner("Supervisor is coordinating the specialist agents..."):
                resume_text=extract_pdf(uploaded)
                result=run_career_workflow(resume_text=resume_text,profile=profile,target_role=target,
                    duration=duration,hours_per_week=hours,level="Beginner",task="full_analysis")
                st.session_state.agent_result=result
                st.session_state.analysis=result.get("analysis")
                save_analysis(uid,uploaded.name,target,result.get("analysis",{}))
            st.success("Agent workflow completed. Review each agent's output and execution trace below.")
        except Exception as exc:
            st.error(f"The agent workflow could not complete: {exc}")
    result=st.session_state.get("agent_result")
    if result:
        st.divider()
        st.subheader("Shared outcome")
        a,b,c=st.columns(3)
        a.metric("Agents completed",len(result.get("completed",[])))
        b.metric("Skills detected",len(result.get("skills",[])))
        b_role=result.get("target_role") or "Not selected"
        c.metric("Target role",b_role)
        if result.get("analysis"):
            st.markdown("**Resume summary**")
            st.write(result["analysis"].get("summary",""))
            st.write("**Detected skills:**",", ".join(result.get("skills",[])) or "None detected")
        if result.get("roles"):
            st.subheader("Career Agent recommendations")
            st.dataframe(pd.DataFrame([{"Role":r["title"],"Profile alignment":r["match"],"Strengths":", ".join(r["strengths"]),"Priority gaps":", ".join(r["gaps"])} for r in result["roles"][:6]]),use_container_width=True,hide_index=True)
        if result.get("gaps"):
            st.subheader("Skill Gap Agent findings")
            st.write("**Already available:**",", ".join(result["gaps"].get("available",[])) or "None detected")
            st.write("**Priority gaps:**",", ".join(result["gaps"].get("missing",[])) or "None identified")
            st.progress(result["gaps"].get("coverage",0)/100)
            st.caption(f"Required skill coverage: {result['gaps'].get('coverage',0)}%")
        if result.get("roadmap"):
            st.subheader("Learning Planner Agent roadmap")
            for phase in result["roadmap"]:
                with st.expander(f"{phase['phase']} · {phase['duration']}"):
                    st.write(phase["goal"])
                    for task_item in phase.get("tasks",[]): st.write("- "+task_item)
                    st.caption("Portfolio milestone: "+phase.get("project",""))
        if result.get("resources"):
            st.subheader("Resource Agent results")
            for item in result["resources"]:
                st.markdown(f"**{item['skill'].title()}** · [{item['title']}]({item['url']})")
        st.subheader("Agent execution trace")
        for i,event in enumerate(result.get("messages",[]),1):
            with st.expander(f"Step {i} · {event['agent']} — {event['action']}"):
                st.write(event["result"])
        st.caption("The trace shows actual graph-node routing and Python tool execution. AI output quality depends on configuring GEMINI_API_KEY; deterministic local tools remain available without it.")

if page=="Overview":
    hero("Your career workspace",f"Good to see you, {user['name'].split()[0]}.","A clear view of your profile, career direction and next learning steps.")
    histories=list_analyses(uid)
    roads=list_roadmaps(uid)
    interviews=list_interviews(uid)
    detected=len(analysis.get("skills",[])) if analysis else 0
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Resume analyses",len(histories))
    c2.metric("Skills detected",detected if analysis else "—")
    c3.metric("Saved roadmaps",len(roads))
    c4.metric("Interview sessions",len(interviews))
    st.subheader("Continue where you left off")
    left,right=st.columns([1.25,1],gap="large")
    with left:
        st.markdown('<div class="cc-panel"><h3>Career profile</h3><p class="cc-muted">Your current career target and profile information.</p></div>',unsafe_allow_html=True)
        st.write("**Target role:**",profile.get("target_role") or "Not set")
        st.write("**Education:**",profile.get("education") or "Not added")
        st.write("**Interests:**",profile.get("interests") or "Not added")
        if analysis:
            st.write("**Latest detected skills:**",", ".join(analysis.get("skills",[])[:12]) or "No skills found")
        else:
            st.info("Upload your resume in Resume Intelligence to generate your first profile.")
    with right:
        st.markdown('<div class="cc-panel"><h3>Recent activity</h3><p class="cc-muted">Your latest saved work.</p></div>',unsafe_allow_html=True)
        if histories:
            for h in histories[:5]: st.write(f"**{h['created_at']}** · {h['filename']}")
        else: st.caption("Resume analyses will appear here.")
        st.markdown("---")
        st.write("**Quick actions**")
        st.write("Use the left navigation to analyze a resume, compare a job description, or create a learning roadmap.")

elif page=="Resume Intelligence":
    hero("Profile analysis","Resume Intelligence","Extract your experience and skills, identify improvement areas, and explore suitable career directions.")
    col1,col2=st.columns([1.3,1])
    with col1: pdf=st.file_uploader("Upload a text-based PDF resume",type=["pdf"])
    with col2:
        target=st.text_input("Target role (optional)",value=profile.get("target_role",""))
        level=st.selectbox("Career stage",["Student / Fresher","0–2 years","2–5 years","5+ years"])
    if st.button("Analyze resume",type="primary",disabled=pdf is None):
        try:
            with st.spinner("Extracting resume text and analyzing profile..."):
                text=extract_pdf(pdf)
                result=analyze_resume(text,target,level)
                result["recommended_roles"]=recommend_roles(result.get("skills",[]),profile, result.get("education",""))
                st.session_state.analysis=result
                save_analysis(uid,pdf.name,target,result)
            st.success("Analysis completed and saved to your account.")
        except Exception as e: st.error(str(e))
    if analysis:
        st.divider()
        m1,m2,m3=st.columns(3)
        m1.metric("Detected skills",len(analysis.get("skills",[])))
        m2.metric("Career directions",len(analysis.get("recommended_roles",[])))
        m3.metric("Profile status",analysis.get("readiness","Initial"))
        st.subheader("Profile summary"); st.write(analysis.get("summary",""))
        a,b=st.columns(2)
        with a:
            st.markdown("**Detected skills**")
            st.write(", ".join(analysis.get("skills",[])) or "No skills detected")
        with b:
            st.markdown("**Skills to strengthen**")
            st.write(", ".join(analysis.get("missing_skills",[])) or "No major gaps detected")
        st.subheader("Resume improvement suggestions")
        for tip in analysis.get("resume_tips",[]): st.markdown(f"- {tip}")
        st.subheader("Career directions")
        for role in analysis.get("recommended_roles",[]):
            with st.expander(f"{role['title']} · {role['match']}"):
                st.write(role["reason"])
                st.write("**Matching skills:**",", ".join(role["strengths"]) or "None detected")
                st.write("**Skills to develop:**",", ".join(role["gaps"]) or "No listed gaps")
        st.download_button("Download analysis report",analysis_pdf(user["name"],analysis,target),"CareerCompass_Report.pdf","application/pdf")
        st.divider()
        st.subheader("Compare two resume versions")
        st.caption("Upload an older and a newer resume to compare detected skills. This comparison is based on text extraction and the current skill catalogue.")
        old_pdf,new_pdf=st.columns(2)
        with old_pdf: old_file=st.file_uploader("Older resume (PDF)",type=["pdf"],key="old_resume")
        with new_pdf: new_file=st.file_uploader("Newer resume (PDF)",type=["pdf"],key="new_resume")
        if st.button("Compare resume versions",disabled=old_file is None or new_file is None):
            try:
                old_skills=set(__import__("core.engine",fromlist=["detect_skills"]).detect_skills(extract_pdf(old_file)))
                new_skills=set(__import__("core.engine",fromlist=["detect_skills"]).detect_skills(extract_pdf(new_file)))
                c1,c2=st.columns(2)
                with c1:
                    st.write("**Newly detected skills**")
                    st.write(", ".join(sorted(new_skills-old_skills)) or "No newly detected skills")
                with c2:
                    st.write("**No longer detected**")
                    st.write(", ".join(sorted(old_skills-new_skills)) or "No skills disappeared")
            except Exception as exc: st.error(str(exc))

elif page=="Career Explorer":
    hero("Explore possibilities","Career Explorer","Compare career paths using a transparent skill-overlap model and your stated interests.")
    if not analysis:
        st.info("Analyze a resume first to personalize career recommendations.")
    else:
        selected=st.multiselect("Career paths to compare",[r["title"] for r in analysis.get("recommended_roles",[])],default=[r["title"] for r in analysis.get("recommended_roles",[])[:4]])
        if selected:
            rows=[r for r in analysis.get("recommended_roles",[]) if r["title"] in selected]
            df=pd.DataFrame([{"Career":r["title"],"Skill overlap (%)":r["score"],"Matching skills":", ".join(r["strengths"]),"Skills to develop":", ".join(r["gaps"])} for r in rows])
            st.dataframe(df,use_container_width=True,hide_index=True)
            st.bar_chart(df.set_index("Career")["Skill overlap (%)"])
            st.caption("Scores represent weighted skill overlap from the available profile data. They are not hiring probabilities or aptitude measurements.")
        st.subheader("Career interest assessment")
        with st.form("assessment"):
            interests=st.multiselect("Which work areas interest you?",["Building applications","Working with data","AI and automation","Cloud infrastructure","Security and investigation","Design and user experience","Business and analysis"])
            preference=st.selectbox("What do you enjoy most?",["Building things","Solving analytical problems","Researching and experimenting","Planning and communicating"])
            submit=st.form_submit_button("Find interest-aligned roles",type="primary")
        if submit:
            recs=career_assessment(interests,preference)
            for r in recs: st.write(f"**{r['role']}** — {r['why']}")

elif page=="Job Match":
    hero("Application preparation","Job Description Match","Compare your analyzed profile with a real job description and identify evidence-backed gaps.")
    if not analysis:
        st.info("Analyze your resume first.")
    else:
        jd=st.text_area("Paste job description",height=240,placeholder="Paste the responsibilities, requirements and qualifications...")
        if st.button("Compare resume with job",type="primary",disabled=len(jd.strip())<40):
            result=match_job_description(jd,analysis)
            st.session_state.job_match=result
        result=st.session_state.get("job_match")
        if result:
            st.metric("Requirement alignment",f"{result['score']}%")
            a,b=st.columns(2)
            with a:
                st.markdown("**Requirements found**")
                for x in result["matched"]: st.write("✓ "+x)
            with b:
                st.markdown("**Skills not detected**")
                for x in result["missing"]: st.write("• "+x)
            st.subheader("Suggested next steps")
            for x in result["suggestions"]: st.markdown("- "+x)
            st.caption("This is a keyword-based guidance aid, not an ATS simulation or shortlisting prediction.")

elif page=="Skill Gap":
    hero("Targeted development","Skill Gap Analysis","Understand the distance between your current profile and a selected career path.")
    if not analysis: st.info("Analyze a resume first.")
    else:
        roles=[r["title"] for r in analysis.get("recommended_roles",[])]
        role=st.selectbox("Target career",roles or ["Backend Developer"])
        gap=skill_gap(role,analysis.get("skills",[]))
        st.metric("Required skill coverage",f"{gap['coverage']}%")
        st.progress(gap["coverage"]/100)
        x,y=st.columns(2)
        with x:
            st.markdown("**Skills you already have**")
            for s in gap["available"]: st.write("✓ "+s)
        with y:
            st.markdown("**Priority gaps**")
            for s in gap["missing"]: st.write("• "+s)
        st.subheader("Manual proficiency notes")
        st.caption("Use this to record your self-assessed confidence. It does not change resume-detected skills.")
        for skill in gap["required"]:
            options=["Not started","Beginner","Practicing","Confident"]
            current=get_skill_proficiency(uid,skill)
            chosen=st.select_slider(skill,options=options,value=current if current in options else "Not started",key=f"prof_{role}_{skill}")
            if chosen!=current: save_skill_proficiency(uid,skill,chosen)

elif page=="Learning Roadmap":
    hero("Structured learning","Learning Roadmap","Create a realistic plan, save it to your account, and track completion across sessions.")
    if not analysis: st.info("Analyze a resume first to generate a personalized roadmap.")
    else:
        roles=[r["title"] for r in analysis.get("recommended_roles",[])] or ["Backend Developer"]
        with st.form("roadmap_form"):
            role=st.selectbox("Target role",roles)
            duration=st.selectbox("Duration",["4 weeks","8 weeks","12 weeks"])
            hours=st.slider("Available study hours per week",2,30,8)
            level=st.selectbox("Current level",["Beginner","Intermediate"])
            generate=st.form_submit_button("Generate and save roadmap",type="primary")
        if generate:
            phases=build_roadmap(role,analysis,duration,hours,level)
            rid=save_roadmap(uid,role,duration,phases)
            st.session_state.active_roadmap=rid
            st.success("Roadmap saved. Your progress will persist.")
        saved=list_roadmaps(uid)
        if saved:
            selected_id=st.selectbox("Open saved roadmap",options=[r["id"] for r in saved],format_func=lambda i: next(f"{r['role']} · {r['created_at']}" for r in saved if r["id"]==i),key="roadmap_select")
            data=next(r for r in saved if r["id"]==selected_id)
            done,total=roadmap_progress(uid,selected_id)
            st.metric("Task completion",f"{done}/{total}")
            st.progress(done/total if total else 0)
            for phase in data["phases"]:
                with st.expander(f"{phase['phase']} · {phase['duration']}",expanded=True):
                    st.write(phase["goal"])
                    for task in phase["tasks"]:
                        checked=task["done"]
                        new=st.checkbox(task["task"],value=checked,key=f"task_{selected_id}_{task['id']}")
                        if new!=checked: set_task_done(uid,selected_id,task["id"],new); st.rerun()
                    st.info("Portfolio milestone: "+phase["project"])

elif page=="Interview Studio":
    hero("Practice and improve","Interview Studio","Generate role-specific questions, write practice answers, and receive constructive feedback.")
    if not analysis: st.info("Analyze your resume first.")
    else:
        roles=[r["title"] for r in analysis.get("recommended_roles",[])] or ["Backend Developer"]
        with st.form("interview"):
            role=st.selectbox("Target role",roles)
            category=st.selectbox("Question category",["Mixed","Technical","Programming","OOP","DBMS","SQL","DSA","HR","Project"])
            difficulty=st.selectbox("Difficulty",["Beginner","Intermediate","Advanced"])
            go=st.form_submit_button("Generate questions",type="primary")
        if go: st.session_state.questions=generate_questions(role,category,difficulty,analysis)
        for i,q in enumerate(st.session_state.get("questions",[])):
            with st.expander(f"{i+1}. {q['question']}"):
                st.caption(q["category"])
                answer=st.text_area("Your answer",key=f"mock_answer_{i}",height=120)
                if st.button("Evaluate answer",key=f"evaluate_{i}",disabled=not answer.strip()):
                    feedback=evaluate_answer(q["question"],answer,q["answer_points"])
                    save_interview(uid,role,q["question"],answer,feedback)
                    st.write("**Feedback:**",feedback["feedback"])
                    st.write("**Concepts to include:**",", ".join(feedback["missing_concepts"]) or "No obvious omissions from the answer checklist.")
                    st.caption("AI feedback is an aid for practice, not a definitive interview score.")
        history=list_interviews(uid)
        if history:
            st.subheader("Previous practice")
            st.write(f"{len(history)} answers saved.")

elif page=="Career Resources":
    hero("Free learning library","Career Resources","A curated starting point for learning the skills that appear in your profile gaps.")
    if not analysis:
        st.info("Analyze a resume first to get skill-specific resources.")
    else:
        missing=analysis.get("missing_skills",[])
        selected=st.multiselect("Choose skills",missing,default=missing[:5])
        resources=resources_for_skills(selected)
        if resources:
            for item in resources:
                st.markdown(f"**{item['skill'].title()}** · [{item['title']}]({item['url']})")
        else:
            st.info("No curated resource links are available for these skills yet. Use the official documentation for the technology and verify the source before studying.")
        st.caption("Links are a curated starting list. Check current availability and course terms on the provider's website.")

elif page=="Career Advisor":
    hero("Ask and explore","AI Career Advisor","Get guidance grounded in your analyzed profile and saved career context.")
    history=list_chat(uid)
    for m in history:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    prompt=st.chat_input("Ask about career paths, skills, projects or interviews...")
    if prompt:
        save_chat(uid,"user",prompt)
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Preparing guidance..."):
                answer=advisor_response(prompt,profile,analysis)
                st.markdown(answer)
        save_chat(uid,"assistant",answer)

elif page=="My Profile":
    hero("Personal information","My Profile","Keep your education, interests and career goals up to date.")
    with st.form("profile"):
        name=st.text_input("Full name",value=user["name"])
        education=st.text_input("Education",value=profile.get("education",""))
        graduation=st.text_input("Graduation year",value=profile.get("graduation_year",""))
        target=st.text_input("Target career role",value=profile.get("target_role",""))
        interests=st.text_input("Interests (comma separated)",value=profile.get("interests",""))
        save=st.form_submit_button("Save profile",type="primary")
    if save:
        save_profile(uid,{"name":name,"education":education,"graduation_year":graduation,"target_role":target,"interests":interests})
        st.success("Profile updated.")
    st.divider()
    st.subheader("Data and privacy")
    st.write("Your account, profile, roadmap tasks, interview practice history and chat history are stored in the local SQLite database.")
    st.write("When Gemini is configured, relevant prompt content, including resume-derived text or profile context, may be sent to Google's Gemini API.")
