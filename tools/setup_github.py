import json, subprocess, time, pathlib
O="tgopinath1992"; B=pathlib.Path(__file__).parent; games=json.loads((B/"mgmt/games.json").read_text()); log=lambda *a: print(*a, flush=True)
def api(method, path, body=None, ok=(422,)):
    for k in range(4):
        r=subprocess.run(["gh","api","-X",method,path]+(["--input","-"] if body is not None else []),input=json.dumps(body) if body is not None else None,capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout) if r.stdout.strip() else {}
        if any(f"HTTP {c}" in r.stderr for c in ok): return None
        if "rate limit" in r.stderr.lower() or "HTTP 5" in r.stderr: time.sleep(45*(k+1)); continue
        log("ERR",method,path,r.stderr.strip()[:200]); return None
def gql(q, **v):
    r=subprocess.run(["gh","api","graphql","--input","-"],input=json.dumps({"query":q,"variables":v}),capture_output=True,text=True)
    d=json.loads(r.stdout or "{}")
    if d.get("errors") or r.returncode: log("GQL",r.stderr[:200],str(d.get("errors"))[:300])
    return d.get("data") or {}
LABELS={"mechanics":"d9730d","ui":"8a63d2","assets":"1f8a70","image-generation":"c2478f","animation":"3b82c4","audio":"7a6a2e","accessibility":"0e7c86","localization":"5b6abf","testing":"4d7c0f","performance":"b45309","publishing":"2563a8","bug":"c62828","improvement":"2e7d5b"}
MILES=["Game design","Prototype","Vertical slice","Alpha","Beta","Release candidate","Version 1.0","Future updates"]
STAGES=[("Backlog","GRAY"),("Planning","BLUE"),("Ready","BLUE"),("Development","ORANGE"),("Asset creation","PINK"),("Animation","PINK"),("Testing","YELLOW"),("Review","PURPLE"),("Release ready","GREEN"),("Released","GREEN"),("Blocked","RED")]
DE=[("Test on real Android phones","Install the debug APK from the Build workflow on a small, a mid-range and a large phone. Check touch, sound, vibration, notch and back button, battery and heat over 20 minutes, and saving when the app is closed.",["testing"],"Alpha","Ready"),
("Native read-through of the Tamil text","Read `localization/ta.json` in the game. Fix wording that is stiff or wrong, and any text that is cut off.",["localization"],"Alpha","Ready"),
("More languages","Add the other languages used across BanianTree Games. Check that each script has a font.",["localization"],"Beta","Backlog"),
("Balance with real players","The simulated player reaches the centre in about 93 minutes of ideal play. Collect real times to each layer and adjust `configurations/game.json`.",["mechanics"],"Alpha","Backlog"),
("A reason to dive again","After the second return, add something new to aim for, such as different drill sites or challenge dives.",["mechanics"],"Beta","Backlog"),
("Animate the finds and layer changes","Give new layers and museum finds their own short animation, with a calm version for Less movement.",["animation"],"Alpha","Backlog"),
("Music for each depth","Replace the single cave track with layers that change with depth.",["audio"],"Beta","Backlog"),
("Screen reader and switch access check","Test with TalkBack and keyboard only. Label every control.",["accessibility"],"Beta","Backlog"),
("Performance on low-end phones","Measure frame rate and memory on a phone with 3 GB of memory. Target 30 fps or better.",["performance"],"Alpha","Backlog"),
("Store artwork and trailer","Feature graphic 1024x500, phone screenshots and a 30-second trailer of real play. Save ChatGPT prompts in `asset-prompts/`.",["image-generation","assets"],"Release candidate","Backlog"),
("Play Store release setup","Create the upload key and add it as Actions secrets, write the privacy policy, fill in the listing and data safety form. Needs the owner.",["publishing"],"Release candidate","Blocked"),
("iOS build","The export preset exists. Signing needs a paid Apple Developer account.",["publishing"],"Version 1.0","Blocked")]
board=None
org=gql("query($o:String!){organization(login:$o){id projectsV2(first:20){nodes{id title number url}}}}",o=O)["organization"]
board=next((p for p in org["projectsV2"]["nodes"] if p["title"]=="BanianTree Games"),None)
if not board: board=gql("mutation($o:ID!){createProjectV2(input:{ownerId:$o,title:\"BanianTree Games\"}){projectV2{id title number url}}}",o=org["id"])["createProjectV2"]["projectV2"]
log("board",board["url"])
gql("mutation($p:ID!){updateProjectV2(input:{projectId:$p,public:true,shortDescription:\"All 15 games, from idea to release\"}){projectV2{id}}}",p=board["id"])
f=gql("query($p:ID!){node(id:$p){... on ProjectV2{fields(first:30){nodes{... on ProjectV2SingleSelectField{id name options{id name}}}}}}}",p=board["id"])["node"]["fields"]["nodes"]
st=next(x for x in f if x.get("name")=="Status")
if [o["name"] for o in st["options"]]!=[s[0] for s in STAGES]:
    st=gql("mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]){updateProjectV2Field(input:{fieldId:$f,singleSelectOptions:$o}){projectV2Field{... on ProjectV2SingleSelectField{id options{id name}}}}}",f=st["id"],o=[{"name":n,"color":c,"description":""} for n,c in STAGES])["updateProjectV2Field"]["projectV2Field"]
opt={o["name"]:o["id"] for o in st["options"]}; log("stages",len(opt))
def card(issue, stage):
    i=gql("mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){item{id}}}",p=board["id"],c=issue["node_id"])
    if i: gql("mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,value:{singleSelectOptionId:$o}}){projectV2Item{id}}}",p=board["id"],i=i["addProjectV2ItemById"]["item"]["id"],f=st["id"],o=opt[stage])
for g in games:
    r=f"repos/{O}/{g['slug']}"
    have={l["name"] for l in api("GET",r+"/labels?per_page=100") or []}
    for n,c in LABELS.items():
        if n not in have: api("POST",r+"/labels",{"name":n,"color":c}); time.sleep(.3)
    ms={m["title"]:m["number"] for m in api("GET",r+"/milestones?state=all&per_page=100") or []}
    for m in MILES:
        if m not in ms: ms[m]=(api("POST",r+"/milestones",{"title":m}) or {}).get("number"); time.sleep(.6)
    done={i["title"] for i in api("GET",r+"/issues?state=all&per_page=100") or []}
    todo=DE if g["slug"]=="deep-earth" else [(f"Design and build {g['title']}",f"Number {g['order']} of 15.\n\n- [ ] Finish the design from `documentation/design.md`\n- [ ] Art prompts and first image set\n- [ ] Rules with tests and a pacing simulation\n- [ ] Playable slice\n- [ ] Debug APK and web build\n- [ ] Page on games.baniantreee.com",["mechanics"],"Game design","Backlog")]
    for t,b,l,m,s in todo:
        if t in done: continue
        i=api("POST",r+"/issues",{"title":t,"body":b,"labels":l,"milestone":ms[m]}); time.sleep(1.2)
        if i: card(i,s)
    api("PUT",r+"/branches/main/protection",{"required_status_checks":{"strict":False,"contexts":["game / validate"]},"enforce_admins":False,"required_pull_request_reviews":None,"restrictions":None,"allow_force_pushes":False,"allow_deletions":False})
    log("ready",g["slug"])
log("ALL DONE")
