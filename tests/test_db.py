def test_register_authenticate_and_duplicate(isolated_db):
    ok,_=isolated_db.register_user("Test User","test@example.com","password123")
    assert ok
    assert isolated_db.authenticate("test@example.com","password123")["name"]=="Test User"
    assert isolated_db.authenticate("test@example.com","wrong") is None
    ok,_=isolated_db.register_user("Test User","test@example.com","password123")
    assert not ok

def test_profile_and_user_isolation(isolated_db):
    isolated_db.register_user("A","a@example.com","password123")
    isolated_db.register_user("B","b@example.com","password123")
    a=isolated_db.authenticate("a@example.com","password123")
    b=isolated_db.authenticate("b@example.com","password123")
    isolated_db.save_profile(a["id"],{"education":"B.E.","target_role":"Backend Developer"})
    assert isolated_db.get_profile(a["id"])["education"]=="B.E."
    assert isolated_db.get_profile(b["id"])["education"]==""

def test_roadmap_task_persistence(isolated_db):
    isolated_db.register_user("A","a@example.com","password123")
    u=isolated_db.authenticate("a@example.com","password123")
    rid=isolated_db.save_roadmap(u["id"],"Backend Developer","4 weeks",[{"phase":"Phase 1","duration":"Week 1","goal":"Learn","tasks":["Study SQL"],"project":"API"}])
    road=isolated_db.list_roadmaps(u["id"])[0]
    task=road["phases"][0]["tasks"][0]
    isolated_db.set_task_done(u["id"],rid,task["id"],True)
    assert isolated_db.roadmap_progress(u["id"],rid)==(1,1)


def test_skill_proficiency_persists_per_user(isolated_db):
    isolated_db.register_user("A","a@example.com","password123")
    isolated_db.register_user("B","b@example.com","password123")
    a=isolated_db.authenticate("a@example.com","password123")
    b=isolated_db.authenticate("b@example.com","password123")
    isolated_db.save_skill_proficiency(a["id"],"python","Confident")
    assert isolated_db.get_skill_proficiency(a["id"],"python")=="Confident"
    assert isolated_db.get_skill_proficiency(b["id"],"python")=="Not started"
