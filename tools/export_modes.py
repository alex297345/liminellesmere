"""python export_modes.py    writes notes_page/modes.json: spawns, points, pickups and shut doors of each game and mode, for the switch on the notes site.
   CS2 comes from the_school.vmap; each TF2 mode from its newest map that is finished (maps/<name>.vmf with the walk test build/walk_<name>.npz)."""
import glob, json, os, re, numpy as np; from vmapedit import *; from srctools import VMF, Keyvalues; from paths import *
R=lambda v:[round(float(x)) for x in v]; plan=json.load(open(f"{ROOT}/notes_page/plan.json")); O={}
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); pts=[]; rooms=[]; sp={"CT":[],"T":[]}
for e in M.ids.values():
    if e.type!="CMapEntity": continue
    p=e["entity_properties"]; k=str(p.get("classname"))
    if k in("info_player_counterterrorist","info_player_terrorist"): sp["CT" if "counter" in k else "T"].append(e["origin"][:2])
    if k in("func_bomb_target","func_buyzone"):
        q=np.vstack([M.verts(m) for m in e["children"] if m.type=="CMapMesh"])[:,:2]; a,b=q.min(0),q.max(0); box=R([*a,*b])
        if k=="func_bomb_target": L="AB"[int(p.get("bomb_site_designation") or 0)]; pts.append(dict(at=R((a+b)/2),box=box,mark=L,name="Bomb site "+L,team=""))
for t,q in sp.items(): q=np.array(q,float); a,b=q.min(0)-40,q.max(0)+40; rooms.append(dict(team=t,box=R([*a,*b]),spawns=len(q)))
O["cs2"]=dict(name="Counter-Strike 2",map="the_school",points=sorted(pts,key=lambda p:p["mark"]),rooms=rooms,pickups=[],shut=[])
f3=lambda s:np.array([float(x) for x in s.split()])
def bb(e): v=np.array([[c.x,c.y,c.z] for s in e.solids for c in s.get_bbox()]); return v.min(0),v.max(0)
for key,pre,name in(("koth","koth_school_a","King of the Hill"),("cp","cp_school_a","3 control points")):
    L=sorted((f for f in glob.glob(f"{ROOT}/maps/{pre}*.vmf") if os.path.exists(f"{BUILD}/walk_{os.path.basename(f)[:-4]}.npz") and os.path.exists(f"{TF}/tf/maps/{os.path.basename(f)[:-4]}.bsp")),key=lambda f:int(re.search(r"_a(\d+)\.vmf",f)[1]))
    if not L: print("no finished map for",name); continue
    n=os.path.basename(L[-1])[:-4]
    with open(L[-1],encoding="utf8",errors="replace") as f: v=VMF.parse(Keyvalues.parse(f))
    E=lambda c:[e for e in v.entities if e["classname"]==c]; sps=[(e["TeamNum"],f3(e["origin"])) for e in E("info_player_teamspawn")]; rooms=[]; pts=[]; items=[]
    for e in E("func_respawnroom"):
        a,b=bb(e); t=e["TeamNum"]; rooms.append(dict(team={"2":"RED","3":"BLU"}[t],box=R([*a[:2],*b[:2]]),spawns=sum(bool(q==t and (o[:2]>a[:2]-8).all() and (o[:2]<b[:2]+8).all()) for q,o in sps)))
    caps={e["area_cap_point"]:bb(e) for e in E("trigger_capture_area")}; C=sorted(E("team_control_point"),key=lambda e:int(e["point_index"] or 0))
    for i,e in enumerate(C,1): a,b=caps[e["targetname"]]; pts.append(dict(at=R(f3(e["origin"])[:2]),box=R([*a[:2],*b[:2]]),mark=str(i) if len(C)>1 else "★",name=e["point_printname"][0].upper()+e["point_printname"][1:],team={"2":"RED","3":"BLU"}.get(e["point_default_owner"],"")))
    for e in v.entities:                                                  # health and ammo side by side are one mark
        m=re.match(r"item_(healthkit|ammopack)_(small|medium|full)",e["classname"])
        if not m: continue
        o=f3(e["origin"]); k="h" if m[1]=="healthkit" else "a"; q=next((q for q in items if q[k] is None and abs(q["o"]-o).max()<60),None)
        if q is None: items.append(q:={"o":o,"h":None,"a":None,"n":[]})
        q[k]=m[2][0]; q["n"].append(o)
    r=np.load(f"{BUILD}/walk_{n}.npz")["R"].any(2); shut=[]                # a doorway nobody can stand in is shut in this mode
    for i,(x,y,ax,w,go) in enumerate(plan["doors"]):
        a,b=int((x+5600)/4),int((y+7700)/4)
        if go and not r[max(a-2,0):a+3,max(b-2,0):b+3].any(): shut.append(i)
    O[key]=dict(name=name,map=n,points=pts,rooms=rooms,pickups=[[*R(np.mean(q["n"],0)[:2]),q["h"] or "",q["a"] or ""] for q in items],shut=shut)
json.dump(O,open(f"{ROOT}/notes_page/modes.json","w",encoding="utf8"),separators=(",",":"),ensure_ascii=False)
for k,m in O.items(): print(k,m["map"],"points",[p["name"] for p in m["points"]],"spawns",[(r["team"],r["spawns"]) for r in m["rooms"]],"pickups",len(m["pickups"]),"shut doors",len(m["shut"]),"of",len(plan["doors"]))
