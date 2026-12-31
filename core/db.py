import sqlite3, os, json, hashlib, secrets
from datetime import datetime
DB=os.getenv("CAREERCOMPASS_DB","careercompass.db")

def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c

def init_db():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, salt TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS profiles(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, education TEXT DEFAULT '', graduation_year TEXT DEFAULT '', target_role TEXT DEFAULT '', interests TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS analyses(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, filename TEXT, target_role TEXT, created_at TEXT, result_json TEXT);
        CREATE TABLE IF NOT EXISTS roadmaps(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, role TEXT, duration TEXT, created_at TEXT, phases_json TEXT);
        CREATE TABLE IF NOT EXISTS roadmap_tasks(id INTEGER PRIMARY KEY, roadmap_id INTEGER NOT NULL REFERENCES roadmaps(id) ON DELETE CASCADE, phase_index INTEGER, task_index INTEGER, task TEXT, done INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS interview_sessions(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, role TEXT, question TEXT, answer TEXT, feedback_json TEXT, created_at TEXT);
        CREATE TABLE IF NOT EXISTS chat_history(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, role TEXT, content TEXT, created_at TEXT);
        CREATE TABLE IF NOT EXISTS user_skills(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, skill TEXT NOT NULL, proficiency TEXT NOT NULL, updated_at TEXT NOT NULL, UNIQUE(user_id,skill));
        CREATE INDEX IF NOT EXISTS idx_analyses_user ON analyses(user_id, id DESC);
        CREATE INDEX IF NOT EXISTS idx_roadmaps_user ON roadmaps(user_id, id DESC);
        CREATE INDEX IF NOT EXISTS idx_chat_user ON chat_history(user_id, id);
        """)

def _hash(p,s): return hashlib.pbkdf2_hmac("sha256",p.encode(),s.encode(),180000).hex()

def register_user(name,email,password):
    salt=secrets.token_hex(16)
    try:
        with conn() as c:
            cur=c.execute("INSERT INTO users(name,email,password_hash,salt,created_at) VALUES(?,?,?,?,?)",(name,email,_hash(password,salt),salt,datetime.now().isoformat(timespec="minutes")))
            c.execute("INSERT INTO profiles(user_id) VALUES(?)",(cur.lastrowid,))
        return True,"Account created. Sign in to continue."
    except sqlite3.IntegrityError: return False,"An account with this email already exists."

def authenticate(email,password):
    with conn() as c: r=c.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
    if not r or _hash(password,r["salt"])!=r["password_hash"]: return None
    return {"id":r["id"],"name":r["name"],"email":r["email"]}

def get_profile(uid):
    with conn() as c: r=c.execute("SELECT * FROM profiles WHERE user_id=?",(uid,)).fetchone()
    return dict(r) if r else {}

def save_profile(uid,d):
    with conn() as c:
        c.execute("UPDATE users SET name=? WHERE id=?",(d.get("name",""),uid))
        c.execute("""INSERT INTO profiles(user_id,education,graduation_year,target_role,interests) VALUES(?,?,?,?,?)
        ON CONFLICT(user_id) DO UPDATE SET education=excluded.education,graduation_year=excluded.graduation_year,target_role=excluded.target_role,interests=excluded.interests""",
        (uid,d.get("education",""),d.get("graduation_year",""),d.get("target_role",""),d.get("interests","")))

def save_analysis(uid,filename,target,result):
    with conn() as c: c.execute("INSERT INTO analyses(user_id,filename,target_role,created_at,result_json) VALUES(?,?,?,?,?)",(uid,filename,target,datetime.now().strftime("%Y-%m-%d %H:%M"),json.dumps(result)))

def list_analyses(uid):
    with conn() as c: rows=c.execute("SELECT filename,target_role,created_at FROM analyses WHERE user_id=? ORDER BY id DESC",(uid,)).fetchall()
    return [dict(r) for r in rows]

def save_roadmap(uid,role,duration,phases):
    with conn() as c:
        cur=c.execute("INSERT INTO roadmaps(user_id,role,duration,created_at,phases_json) VALUES(?,?,?,?,?)",(uid,role,duration,datetime.now().strftime("%Y-%m-%d %H:%M"),json.dumps(phases)))
        rid=cur.lastrowid
        for pi,p in enumerate(phases):
            for ti,t in enumerate(p.get("tasks",[])):
                c.execute("INSERT INTO roadmap_tasks(roadmap_id,phase_index,task_index,task) VALUES(?,?,?,?)",(rid,pi,ti,t))
    return rid

def list_roadmaps(uid):
    with conn() as c:
        rs=c.execute("SELECT * FROM roadmaps WHERE user_id=? ORDER BY id DESC",(uid,)).fetchall()
        out=[]
        for r in rs:
            phases=json.loads(r["phases_json"])
            tasks=c.execute("SELECT * FROM roadmap_tasks WHERE roadmap_id=? ORDER BY phase_index,task_index",(r["id"],)).fetchall()
            by={}
            for t in tasks: by.setdefault(t["phase_index"],[]).append({"id":t["id"],"task":t["task"],"done":bool(t["done"])})
            # Attach task completion state using task rows in original order.
            out.append({"id":r["id"],"role":r["role"],"duration":r["duration"],"created_at":r["created_at"],"phases":[{**p,"tasks":[{"id":x["id"],"task":x["task"],"done":x["done"]} for x in by.get(i,[])]} for i,p in enumerate(phases)]})
    return out

def set_task_done(uid,rid,taskid,done):
    with conn() as c:
        c.execute("UPDATE roadmap_tasks SET done=? WHERE id=? AND roadmap_id=? AND roadmap_id IN (SELECT id FROM roadmaps WHERE user_id=?)",(int(done),taskid,rid,uid))

def roadmap_progress(uid,rid):
    with conn() as c:
        row=c.execute("SELECT COUNT(*) total, COALESCE(SUM(done),0) done FROM roadmap_tasks t JOIN roadmaps r ON r.id=t.roadmap_id WHERE r.user_id=? AND r.id=?",(uid,rid)).fetchone()
    return row["done"],row["total"]

def save_interview(uid,role,question,answer,feedback):
    with conn() as c: c.execute("INSERT INTO interview_sessions(user_id,role,question,answer,feedback_json,created_at) VALUES(?,?,?,?,?,?)",(uid,role,question,answer,json.dumps(feedback),datetime.now().isoformat(timespec="minutes")))

def list_interviews(uid):
    with conn() as c: return [dict(r) for r in c.execute("SELECT role,question,created_at FROM interview_sessions WHERE user_id=? ORDER BY id DESC",(uid,)).fetchall()]

def save_chat(uid,role,content):
    with conn() as c: c.execute("INSERT INTO chat_history(user_id,role,content,created_at) VALUES(?,?,?,?)",(uid,role,content,datetime.now().isoformat(timespec="minutes")))

def list_chat(uid,limit=40):
    with conn() as c: rows=c.execute("SELECT role,content FROM chat_history WHERE user_id=? ORDER BY id DESC LIMIT ?",(uid,limit)).fetchall()
    return [dict(r) for r in reversed(rows)]


def save_skill_proficiency(uid,skill,proficiency):
    with conn() as c:
        c.execute("""INSERT INTO user_skills(user_id,skill,proficiency,updated_at) VALUES(?,?,?,?)
        ON CONFLICT(user_id,skill) DO UPDATE SET proficiency=excluded.proficiency,updated_at=excluded.updated_at""",
        (uid,skill,proficiency,datetime.now().isoformat(timespec="minutes")))

def get_skill_proficiency(uid,skill):
    with conn() as c:
        r=c.execute("SELECT proficiency FROM user_skills WHERE user_id=? AND skill=?",(uid,skill)).fetchone()
    return r["proficiency"] if r else "Not started"
