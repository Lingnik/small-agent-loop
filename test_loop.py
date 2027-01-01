"""Tests ./loop on a temporary copy, with a stand-in for the claude command."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
T = Path(tempfile.mkdtemp()); (T/"bin").mkdir(); (T/"r").mkdir()
shutil.copy(Path(__file__).with_name(os.environ.get("LOOP_FILE") or "loop"), T/"r/loop")
(T/"bin/claude").write_text(f'''#!/usr/bin/env python3
import json,sys,os
p="{T}/agents.json"; A=json.load(open(p)) if os.path.exists(p) else []
a=sys.argv[1:]; F=lambda n: os.path.exists("{T}/"+n)
if a[0]=="stop": open("{T}/stopped","a").write(a[1]+" "); sys.exit(F("failstop"))
if a[0]=="agents" and F("faillist"): sys.exit(1)
if a[0]=="agents": print(json.dumps(A))
elif a[0]=="--bg":
    A.append(dict(kind="background",name=a[a.index("-n")+1],id="%08d"%len(A),sessionId="%08d-x"%len(A),state="working")); open("{T}/prompt","w").write(a[-1]); open("{T}/env","w").write(" ".join(sorted(os.environ)))
elif a[0]=="rm": A=[x for x in A if x["id"]!=a[1]]
json.dump(A,open(p,"w"))
'''); os.chmod(T/"bin/claude",0o755)
Q=T/"q.jsonl"; now=time.time()
def q(week,five,age=0,reset=None,five_reset=None,extra=()):
    rows=list(extra)+[dict(ts=now-age*60,session="00000000-x",cost=1.5,rate_limits=dict(seven_day=dict(used_percentage=week,resets_at=reset or now+86400),five_hour=dict(used_percentage=five,resets_at=five_reset or now+3600)))]
    Q.write_text("\n".join(map(json.dumps,rows))+"\n")
env=dict(os.environ,LOOP_QUOTA_FILE=str(Q),LOOP_AGENTS="1",LOOP_GOALS="first,second",LOOP_PATH=f"{T}/bin:/opt/homebrew/bin:/usr/bin:/bin")
def L(*a): 
    p=subprocess.run([sys.executable,str(T/"r/loop"),*a],env=env,capture_output=True,text=True); return p.stdout+p.stderr
def st(i): 
    import re; t=(T/"r/board.md").read_text(); m=re.search(rf"## {i}:.*?\nstatus: (.*)",t); return m and m[1]
def state(**k):
    A=json.load(open(T/"agents.json")); A[-1].update(k); json.dump(A,open(T/"agents.json","w"))
runs=lambda:(T/"r/runs.log").read_text()
subprocess.run(["git","init","-q",str(T/"r")])
(T/"r/.gitignore").write_text("state.json\n*.lock\n")
(T/"r/board.md").write_text("# Board\ntop\n\n## a1: First\nstatus: ready\nWant: x\n\n## b1: Second\nstatus: waiting for a1\nWant: y\n\n## c1: Third\nstatus: blocked: money\n")
def ok(n,c): print("ok  " if c else "FAIL",n); 
q(90,1); L("tick"); ok("hold on weekly quota", st("a1")=="ready" and "HOLD" in runs())
q(20,80); L("tick"); ok("hold on five-hour", st("a1")=="ready")
q(84,1,age=90); L("tick"); ok("hold: stale and under 5 points (84 vs 85.7)", st("a1")=="ready")
old=dict(ts=now-9e5,rate_limits=dict(seven_day=dict(used_percentage=99,resets_at=now-86400*6)))
q(20,1,extra=[old]); out=L("tick"); ok("start, old window ignored "+out, st("a1")=="claimed" and "START a1 worker" in runs())
e=(T/"env").read_text().split(); ok("clean env", not any(x.startswith(("SSH_","CLAUDE")) or ("TOKEN" in x and x != "CLAUDE_CODE_OAUTH_TOKEN") for x in e))
L("tick"); ok("one at a time", runs().count("START")==1)
print(L("set","a1","nonsense").strip()); L("set","a1","check"); state(state="done"); L("tick")
ok("check goes to a checker", "START a1 checker" in runs() and "You had no part" in (T/"prompt").read_text())
L("set","a1","done"); state(state="done"); L("tick")
ok("done archived, b1 released and started", "a1: First" in (T/"r/done.md").read_text() and st("a1") is None and st("b1")=="claimed")
for _ in range(11): state(state="done"); L("tick")
ok("quiet agent retried once", "no result" in runs() and runs().count("START b1")==2)
state(state="failed"); L("tick"); ok("then blocked", st("b1").startswith("blocked: two agents"))
last=lambda: json.loads((T/"r/state.json").read_text())["agents"][-1]; n=last()["name"]
ok("nothing waiting, so an agent chooses, for the goal whose turn it is", n.startswith("open-second") and "Nobody has assigned" in (T/"prompt").read_text() and n in (T/"prompt").read_text())
ok("cannot take what is blocked, done, or misnamed", "is taken" in L("take",n,"c1","x") and "already in done" in L("take",n,"a1","x") and "lower-case" in L("take",n,"A b","x") and last()["item"]==n)
L("take",n,"n1","New thing"); ok("takes its own new item", st("n1")=="claimed" and last()["item"]=="n1" and "TAKE n1" in runs()); ok("only one item each", "not an agent without" in L("take",n,"n2","x") and st("n2") is None)
L("tick"); ok("keeps working on it", st("n1")=="claimed" and runs().count("START open")==1)
state(state="working",status="idle"); [L("tick") for _ in range(4)]; ok("idle but still claimed keeps its agent", st("n1")=="claimed" and "END n1" not in runs())
L("set","n1","check"); L("tick"); L("tick"); ok("settled and idle is given two checks", "END n1" not in runs()); (T/"r/.git/index.lock").touch(); subprocess.Popen(["sh","-c",f"sleep 4; rm {T}/r/.git/index.lock"]); L("tick"); ok("then it ends", "END n1" in runs()); ok("waits for a git lock", "ERROR" not in runs() and "n1 chooser: check" in subprocess.run(["git","-C",str(T/"r"),"log"],capture_output=True,text=True).stdout); L("set","n1","done"); state(state="done"); L("tick"); ok("own item archived, next chooser starts", st("n1") is None and "n1: New thing" in (T/"r/done.md").read_text() and runs().count("START open")==2)
state(state="done"); L("tick"); ok("took nothing, so the other goal is asked", "took nothing" in runs() and last()["goal"]=="second")
state(state="done"); L("tick"); L("tick"); ok("both rest, dry logged once", runs().count("DRY")==1 and not json.loads((T/"r/state.json").read_text())["agents"])
ps=[subprocess.Popen([sys.executable,str(T/"r/loop"),"set",i,s],env=env) for _ in range(15) for i,s in(("b1","ready"),("c1","ready"))]; [p.wait() for p in ps]
ok("30 parallel edits intact", st("b1")==st("c1")=="ready" and (T/"r/board.md").read_text().count("## ")==2)
q(99,1,age=600,reset=now-3600); L("tick"); ok("just after a reset, holds on an old reading", st("b1")=="ready"); q(99,1,age=1400,reset=now-43200); L("tick"); ok("starts 12 h after a reset with only old readings", st("b1")=="claimed")
print(L("start").strip(), "|", L("start").strip()); time.sleep(3); ok("daemon up","running" in L("status")); print(L("stop","--now").strip()); ok("stop --now returns item", st("b1")=="ready" and "stopped" in L("status"))
L("set","c1","blocked: x"); env["LOOP_AGENTS"]="3"; L("stop","--now"); q(20,1); (T/"agents.json").write_text("[]"); (T/"r/board.md").write_text("# B\n"+"".join(f"\n## m{i}: M{i}\nstatus: ready\nx\n" for i in range(5)))
[L("tick") for _ in range(5)]; ok("three at once, highest first", [st(f"m{i}") for i in range(5)]==["claimed"]*3+["ready"]*2 and "3 of at most 3" in L("status"))
A=json.load(open(T/"agents.json")); A[1]["state"]="done"; json.dump(A,open(T/"agents.json","w")); L("set","m1","done"); W=T/"r/work/m1"; [(W/p).mkdir(parents=True) for p in ("tmp/node_modules/x","check/tmp/.venv","tmp/runs","out")]; [(W/p).write_bytes(b"x"*(n<<20)) for p,n in (("tmp/big.zip",6),("tmp/node_modules/x/a",0),("check/tmp/.venv/a",0),("tmp/runs/note",0),("out/big",6))]
env["LOOP_DISK_MIN"]="9e9"; L("tick"); ok("holds when the disk is low", "HOLD, disk" in runs() and st("m3")=="ready"); env["LOOP_DISK_MIN"]="1"; L("tick"); ok("a done item keeps only small scratch files", sorted(str(p.relative_to(W)) for p in W.rglob("*") if p.is_file())==["out/big","tmp/runs/note"])
ok("one ends, the others keep theirs, the next starts", st("m1") is None and [st(f"m{i}") for i in (0,2,3,4)]==["claimed"]*3+["ready"])
L("stop","--now"); (T/"agents.json").write_text("[]"); (T/"r/state.json").write_text(json.dumps(dict(rest=dict(second=now+9999)))); (T/"r/board.md").write_text("# B\n"+"".join(f"\n## {i}: X\nstatus: ready\n{g}\n" for i,g in(("g1",""),("g2",""),("g3",""),("h1","goal: other"),("h2","goal: other"))))
for _ in range(3): L("tick")
ok("agents split between two goals", [st(i) for i in("g1","g2","g3","h1","h2")]==["claimed","claimed","ready","claimed","ready"])
L("stop","--now"); (T/"agents.json").write_text("[]"); (T/"r/state.json").write_text("{}"); env["LOOP_AGENTS"]="4"; (T/"r/board.md").write_text("# B\n\n## i1: Idea\nstatus: idea\ngoal: second\n\n## r1: R\nstatus: ready\nx\n")
for _ in range(4): L("tick")
A=json.loads((T/"r/state.json").read_text())["agents"]; ok("waiting work first, ideas left alone, goals even", [a["goal"] for a in A]==["first","second","first","second"] and A[0]["item"]=="r1" and st("i1")=="idea")
L("take",A[1]["name"],"i1","Idea"); ok("takes an idea", st("i1")=="claimed"); ok("two agents cannot take it", "is taken" in L("take",A[3]["name"],"i1","Idea"))
L("take",A[3]["name"],"i2","Mine"); ok("a new item carries its goal", "status: claimed\ngoal: second" in (T/"r/board.md").read_text().split("## i2")[1]); L("stop","--now"); ok("stop --now frees them", [st(i) for i in ("r1","i1","i2")]==["ready"]*3)
(T/"agents.json").write_text("[]"); (T/"r/state.json").write_text("{}"); env["LOOP_AGENTS"]="1"; (T/"r/board.md").write_text("# B\n\n## z1: Z\nstatus: ready\n\n## No id here\nstatus: ready\n\n## z2: Z\nstatus: Ready\n")
s=L("status"); ok("status names items it cannot read", s.count("SKIPPED")==2 and "No id here" in s and "z2" in s)
L("tick"); (T/"failstop").touch(); s=L("stop","--now"); ok("a failed stop keeps the agent and says so", "could not stop" in s and st("z1")=="claimed" and len(json.loads((T/"r/state.json").read_text())["agents"])==1)
(T/"failstop").unlink(); L("stop","--now"); ok("then it stops", st("z1")=="ready"); (T/"agents.json").write_text("[]"); (T/"stopped").write_text("")
(T/"faillist").touch(); L("tick"); ok("an agent it cannot find is stopped by name", st("z1").startswith("blocked: the loop could not") and "z1-worker" in (T/"stopped").read_text()); (T/"faillist").unlink()
(T/"agents.json").write_text("[]"); (T/"r/state.json").write_text("{}"); (T/"r/board.md").write_text("# B\n"); G=[]
for i in range(4): L("tick"); G.append(last()["goal"]); L("take",last()["name"],f"t{i}","T"); L("set",f"t{i}","done"); state(state="done"); L("tick") if i==9 else None
ok("two goals take turns with one agent", G[:4]==["first","second","first","second"])
Q.write_text(json.dumps(dict(ts=now,rate_limits=dict(seven_day=None)))+"\n"); ok("a reading without a week is not a crash", "no quota reading" in L("status"))
print(L("status")); print(runs()); print(subprocess.run(["git","-C",str(T/"r"),"log","--oneline"],capture_output=True,text=True).stdout)
