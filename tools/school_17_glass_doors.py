"""Breakable glass and working doors (docs/2026-12-15-glass-and-doors-design.md). Runs last.
glass(M): every see-through pane becomes a func_shatterglass: ONE flat face with Valve's glass_generic_shatter material (anything else does not break,
see docs/2026-12-15-glass-spike-findings.md). The fake reflective windows on solid buildings (window_glass) stay as they are.
Every pane gets tf2_breakable 1/0 for the TF2 converter (set by doors(), which knows the shut rooms)."""
import json, os, math, numpy as np
from paths import *
SEE=("materials/shared/glass_clear.vmat","materials/shared/glass_pale.vmat")
SHATTER="materials/glass/glass_generic_shatter.vmat"
KV=dict(GlassThickness="0.6",GlassInFrame="1",GlassNavIgnore="1",SpawnInvulnerability="3",StartBroken="0",BreakShardless="0",DamageType="1",tf2_breakable="1")
def flat(lo,hi):
    """corners of the middle plane of a thin box"""
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); k=int(np.argmin(hi-lo)); A=[j for j in range(3) if j!=k]; c=(lo[k]+hi[k])/2; P=[]
    for u,w in((lo[A[0]],lo[A[1]]),(hi[A[0]],lo[A[1]]),(hi[A[0]],hi[A[1]]),(lo[A[0]],hi[A[1]])):
        p=[0.,0.,0.]; p[k]=c; p[A[0]]=u; p[A[1]]=w; P.append(tuple(map(float,p)))
    return P
def pane(M,corners,**kv):
    """one shatter-glass panel; returns the entity"""
    m=M.sheet(corners,"glass_clear",64); m["meshData"]["materials"]=[SHATTER]; return M.brush_entity([m["nodeID"]],"func_shatterglass",**{**KV,**kv})
import glass_windows
def window(M,corners,style=None):
    """a clear window (glass_windows.py) in place of a flat pane: breaks at one hit into falling pieces. Panes that are not upright stay shatter glass"""
    P=np.array(corners,float); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)
    if abs(n[2])>.3: return pane(M,corners)
    yaw=math.degrees(math.atan2(n[1],n[0])); Y=np.array([-math.sin(math.radians(yaw)),math.cos(math.radians(yaw)),0])
    w=np.ptp(P@Y); h=np.ptp(P[:,2]); c=(P.min(0)+P.max(0))/2
    e=M.clone(M.ids[8207]); p=e["entity_properties"]; p["model"]=glass_windows.window_model(w,h,style); p["parentname"]=""; p["targetname"]=""; p["solid"]="6"
    e["origin"]=tuple(map(float,c)); e["angles"]=(0.,float(yaw),0.); e["scales"]=(1.,1.,1.); M.count("clear windows"); return e
def to_world(e,p):
    """point in a prop's own space -> world (yaw and scale only, as all our props stand upright)"""
    a=math.radians(e["angles"][1]); s=e["scales"]; x,y,z=p[0]*s[0],p[1]*s[1],p[2]*s[2]; o=e["origin"]
    return (o[0]+x*math.cos(a)-y*math.sin(a),o[1]+x*math.sin(a)+y*math.cos(a),o[2]+z)
I="models/de_inferno/inferno_shop_front_01/inferno_shop_front_"
VALVE_PANES={I+"128_160_glass_01_piece01_breakable.vmdl":[[-.25,-29.12,-33.12],[.25,29.12,33.12]],I+"152_160_glass_01_piece01_breakable.vmdl":[[-.25,-35.12,-29.12],[.25,35.12,29.12]],
 I+"152_160_glass_01_piece02_breakable.vmdl":[[-.25,-16.72,-13.12],[.25,16.72,13.12]],I+"32_160_glass_01_piece_01_breakable.vmdl":[[-.25,-11.61,-33.12],[.25,11.61,33.12]],
 "workshop/content_examples/breakable_glass/breakable_glass_01.vmdl":[[-.375,-20,-38],[.375,20,38]]}          # the user's Valve breakable panes: model bounds
def glass(M):
    n=0
    for i,e in list(M.ids.items()):                               # panes drawn in the map
        if e.type=="CMapMesh" and M.par[i].type!="CMapEntity" and set(e["meshData"]["materials"])<=set(SEE):
            v=M.verts(e); lo,hi=v.min(0),v.max(0)
            if np.sort(hi-lo)[1]<4: continue                         # a glass strip, not a pane
            M.remove(i); window(M,flat(lo,hi)); n+=1
    BB=VALVE_PANES                                             # fixed: bounds.json is remade from the finished map, where these models are gone
    for i,e in list(M.ids.items()):                               # the user's Valve breakable panes, and the glass taken out of our glazed screens
        if e.type!="CMapEntity": continue
        m=str(e["entity_properties"].get("model",""))
        if m in BB and ("breakable" in m.split("/")[-1]):
            lo,hi=np.array(BB[m]); C=[to_world(e,(x,y,z)) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]
            lo_,hi_=np.min(C,0),np.max(C,0); M.remove(i); window(M,flat(lo_,hi_)); n+=1; M.count("Valve breakable panes replaced")
        elif m.startswith("models/shared/"):
            j=f"{PROPS}/{m.split('/')[-1][:-5].split('_x')[0]}.panes.json"
            if os.path.exists(j):
                for y0,y1,z0,z1,x in json.load(open(j)):
                    if y1-y0>2 and z1-z0>2: window(M,[to_world(e,p) for p in((x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1))]); n+=1
    M.count("window panes",n); glass_windows.compile_all()
# ---------------- doors ----------------
# rooms the user asked to keep shut and fixed (notes 94, 95): their doors stay as they are in both games
STATIC=[(-1490,-1276,-5018,-4365),(-1145,-925,-5022,-4698)]
MAIN_SINGLE=[(-1242,-4386)]                                    # single doors on main routes: start open (end of the reception hallway, note 81)
CLOSED_DOUBLE=[(4007,640),(4007,1751),(976,-5347),(3397,673)]  # double doors into classrooms and the staff room: start closed; all other double doors start open
DOUBLE={"room_doors":(117,11,94),"hall_doors_wide":(134,19,94),"hall_doors_narrow":(91,3,94),"library_doors":(117,11,94)}       # width, side light, leaf height (make_school_props.doors)
LEAF={"single":("door_leaf_single",(11,45,66,100)),"low":("door_leaf_low",(11,45,56.8,86)),"teal":("door_leaf_single",(11,45,66,100))}       # the metal doors are white doors now too: every door in the school is the same kind
SINGLE_W={"door_leaf_single":56,"door_leaf_low":56,"door_leaf_hidden":56,"door_leaf_wide":60}
def near(p,L,r=60): return any(abs(p[0]-x)<r and abs(p[1]-y)<r for x,y in L)
def leaf(M,model,hinge,d,opn,start_open,name,win=None,z=None):
    """a swinging leaf hinged at `hinge` (middle of the wall), shut along unit vector d, opening towards opn; win: glass hole (y0,y1,z0,z1) in the leaf"""
    d=np.array(d,float)/np.linalg.norm(d); yaw=math.degrees(math.atan2(-d[0],d[1])); X=np.array([math.cos(math.radians(yaw)),math.sin(math.radians(yaw))])
    h=np.array(hinge[:2])-X*2.2; z0=hinge[2] if z is None else z
    # Doors that should stand open are NOT given the "starts open" setting: the user found that a leaf spawned open cannot be closed again.
    # They start shut, carry a name beginning "odoor_", and open_doors() below has the map open them at the start of every round, as a player would.
    if start_open: name="o"+name
    od="1" if np.dot(opn,X)>0 else "2"; e=M.door(model,(h[0],h[1],z0),yaw,False,name,opendir=od)
    if win:
        y0,y1,a,b=win; P=[(*(h+X*2.2+d*y),z0+zz) for y,zz in((y0,a),(y1,a),(y1,b),(y0,b))]; window(M,P)["entity_properties"]["parentname"]=name      # clear window model riding on the door: shatters clear, like every other window
    clear(M,h,d,X,yaw,opn,z0,SINGLE_W[model] if model in SINGLE_W else o_leaf(model))
    return e,h,d,X,yaw
def o_leaf(model):
    w,side,hd=DOUBLE[model[10:]]; return w/2-side-.5
FURN=("table_","chair_","desk_","bookcase_","bin_","computer_","stool_","cupboard_","bench_s","bench_w","bench_m","couch_","armchair_","box_","cabinet_f","music_stand","keyboard")
def clear(M,h,d,X,yaw,opn,z0,w):
    """the leaf must be able to close and to swing open: take out poster boards across the doorway, move furniture out of the swing"""
    sg=1 if np.dot(opn,X)>0 else -1; pts=[]
    for a in range(0,91,10):
        t=math.radians(a); u=d*math.cos(t)+X*sg*math.sin(t)
        pts+=[h+u*r for r in np.arange(4,w,6)]
    P=np.array(pts)
    for i,e in list(M.ids.items()):
        if e.type=="CMapMesh" and M.par[i].type!="CMapEntity" and set(e["meshData"]["materials"])<={"materials/shared/posters.vmat","materials/shared/felt_blue.vmat","materials/shared/felt_black.vmat","materials/shared/laminate_white.vmat","materials/shared/carpet_brown.vmat"}:
            v=M.verts(e); lo,hi=v.min(0),v.max(0)
            if hi[2]>z0+20 and lo[2]<z0+100 and min(hi[0]-lo[0],hi[1]-lo[1])<4 and ((P[:,0]>lo[0]-1)&(P[:,0]<hi[0]+1)&(P[:,1]>lo[1]-1)&(P[:,1]<hi[1]+1)).any(): M.remove(i); M.count("boards in a door's way removed")
        elif e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).split("/")[-1].startswith(FURN):
            o=np.array(e["origin"][:2])
            if abs(e["origin"][2]-z0)<40 and (np.hypot(*(P-o).T)<16).any():
                n=o+d*(w+20-np.dot(o-h,d)); e["origin"]=(float(n[0]),float(n[1]),e["origin"][2])          # pushed along the wall, past the end of the leaf
                M.count("furniture moved out of a door's swing")
def doors(M):
    k=0; tf2=[]; TEAL=[e for e in M.ids.values() if e.type=="CMapEntity" and "overpass_metal_door01" in str(e["entity_properties"].get("model",""))]
    for e in TEAL:                                             # the metal door standing open at the end of the reception hallway (note 81): a swinging white door that starts open
        if near(e["origin"],MAIN_SINGLE,8): M.__dict__.setdefault("doorlist",[]).append(dict(eid=e["nodeID"],hinge=(-1242.,-4354.,32.),closed=(1.,0.),open=(0.,-1.),kind="teal"))
    for r in getattr(M,"doorlist",[]):
        e=M.ids.get(r["eid"])
        if e is None or any(a<r["hinge"][0]<b and c<r["hinge"][1]<d for a,b,c,d in STATIC): continue
        k+=1; name=f"door_{k}"; op=near(r["hinge"],MAIN_SINGLE); model,win=LEAF[r["kind"]]
        de,h,d,X,yaw=leaf(M,model,r["hinge"],r["closed"],r["open"],op,name,win)
        de["entity_properties"].add("tf2_state",5,"open" if op else "closed")
        tf2.append(("open" if op else "closed",r)); M.remove(r["eid"]); M.count("single doors made to swing")
    for i,e in list(M.ids.items()):                            # double doors: fixed frame, two leaves that open together
        if e.type!="CMapEntity": continue
        m=str(e["entity_properties"].get("model","")).split("/")[-1][:-5]
        if m not in DOUBLE or tuple(e["scales"])!=(1.,1.,1.): continue
        w,side,hd=DOUBLE[m]; o=w/2-side; k+=1; name=f"door_{k}"; o_=e["origin"]; op=not near(o_,CLOSED_DOUBLE)
        pair=[]
        for s in(-1,1):
            nm=name+"ab"[s>0]                                  # each leaf its own name: glass is parented by name, and with one shared name both panes hung on the first leaf
            hl=to_world(e,(0,s*o,0)); dl=np.array(to_world(e,(0,-s,0)))[:2]-np.array(to_world(e,(0,0,0)))[:2]; out=np.array(to_world(e,(1,0,0)))[:2]-np.array(to_world(e,(0,0,0)))[:2]
            de,*_=leaf(M,"door_leaf_"+m,(hl[0],hl[1],o_[2]),dl,out,op,nm,(4,o-.5-4,10,hd-7)); de["entity_properties"].add("tf2_state",5,"open" if op else "closed"); pair.append(de)
        pair[0]["entity_properties"]["slavename"]=pair[1]["entity_properties"]["targetname"]       # the pair still opens and closes together
        e["entity_properties"]["model"]=f"models/shared/{m}_frame.vmdl"; M.count("double doors made to swing")
    for e in M.ids.values():                                   # metal doors that stay fixed (shut rooms): the fixed white door
        if e.type=="CMapEntity" and "overpass_metal_door01" in str(e["entity_properties"].get("model","")): e["entity_properties"]["model"]="models/shared/door_single.vmdl"; M.count("fixed metal doors made white")
    for i in(7851,7852):                                       # the user's two working library doors (Valve metal doors, 60 wide): the same white door, same hinge, same swing
        e=M.ids[i]; a=math.radians(e["angles"][1]); X=np.array([math.cos(a),math.sin(a)]); d=np.array([-math.sin(a),math.cos(a)]); o=np.array(e["origin"][:2])-X
        de,*_=leaf(M,"door_leaf_wide",(o[0],o[1],e["origin"][2]),d,X,False,e["entity_properties"]["targetname"],(13,47,64,98)); de["entity_properties"].add("tf2_state",5,"open"); M.count("library doors made white")      # note 125: they stand open in TF2, where doors are fixed; in CS2 they start shut and work
    M.doors_tf2=tf2
def build(M):
    doors(M)
    glass(M)
    M.remove(7851,7852,8207,8261)                              # the old metal library doors and their windows; they were the templates for doors and window props until here
    nav_seeds(M); open_doors(M)

def nav_seeds(M):
    """CS2 bot navigation: the builder grows the nav mesh from point_nav_walkable entities ("NAVGEN: Skipped... no walkable seeds present" without them). One at every spawn."""
    S=[e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname") in("info_player_terrorist","info_player_counterterrorist","info_deathmatch_spawn")]
    for t in S:
        e=M.clone(t); p=e["entity_properties"]; s_=next(iter(p.a.values()))[0]
        for k in list(p.a): del p.a[k]
        for k,x in dict(classname="point_nav_walkable",targetname="").items(): p.a[k]=[s_,x]
        e["origin"]=(t["origin"][0],t["origin"][1],t["origin"][2]+8.); M.count("nav seeds")

def open_doors(M):
    """a logic_auto that sends Open to every door named odoor_* when the map starts and at each new round"""
    from dmxrw import El
    t=next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="info_player_terrorist"); e=M.clone(t); p=e["entity_properties"]; s_=next(iter(p.a.values()))[0]
    for k in list(p.a): del p.a[k]
    for k,x in dict(classname="logic_auto",targetname="school_open_doors",spawnflags="0").items(): p.a[k]=[s_,x]
    C=[]
    for out in("OnMapSpawn","OnMultiNewRound"):
        c=El("DmeConnectionData"); c.add("outputName",5,out); c.add("targetType",2,7); c.add("targetName",5,"odoor_*"); c.add("inputName",5,"Open"); c.add("overrideParam",5,""); c.add("delay",3,0.2); c.add("timesToFire",2,-1); C.append(c)
    e.a["connectionsData"][1]=C; e["origin"]=(970.,-389.,700.); M.count("door openers")
