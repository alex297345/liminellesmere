"""python add_cp.py tf2_the_school.vmf cp_school_aN.vmf : 3-point control points on the school (add_koth.py makes the King of the Hill version of the same school).
RED starts behind the front block and owns its courtyard, BLU starts behind the back block and owns its courtyard, the yard by the library deck in the middle is neutral.
Points fall in order (front courtyard - middle - back courtyard); holding all three wins. The two blocks are the same building 4544 units apart, so both ends match.
Spawn rooms are ordinary rooms of the school (RED: staff room and its bathroom, BLU: the two classrooms behind the back courtyard), locked in the other version: here their door leaves are taken out and their windows do not break."""
import sys, re, numpy as np, walk_tf2 as W; from srctools import Vec, Output, VMF
SRC,OUT=sys.argv[1:3]; TMP=OUT[:-4]+"_src"; import shutil, os; shutil.copy2(SRC,TMP+".vmf"); vmf,B,P,_=W.load(TMP); os.remove(TMP+".vmf")      # a copy with no .bsp beside it, so the collision comes from the current model files
lo,hi=(-5600,-7700,-16),(5700,3000,240)
L=vmf.create_visgroup("Control points and spawns",(255,200,0)); f3=lambda s:np.array([float(x) for x in s.split()])
for e in list(vmf.entities):
    if e["classname"] in("info_player_teamspawn","info_target"): e.remove()
def ent(c,o=None,**k):
    e=vmf.create_ent(c,**{a:str(b) for a,b in k.items()}); e.visgroup_ids.add(L.id)
    if o is not None: e["origin"]=" ".join("%g"%round(float(x),2) for x in o)
    return e
def brushent(c,a,b,mat,**k): e=ent(c,[(x+y)/2 for x,y in zip(a,b)],**k); s=vmf.make_prism(Vec(*a),Vec(*b),mat=mat).solid; s.visgroup_ids.add(L.id); e.solids.append(s); return e
# ---- spawn rooms: (door opening x0 x1, wall y, a place just inside the room) ----
DOORS={2:[(928,1024,-5347,(976,-5420))],3:[(272,328,1351,(300,1410)),(502,558,1351,(530,1410))]}; NAME={2:"red",3:"blue"}
gone=set()
for t,ds in DOORS.items():
    for x0,x1,y,_in in ds:
        hit=0
        for e in list(vmf.entities):
            if e["classname"]=="prop_static" and "/door_leaf_" in e["model"]:
                o=f3(e["origin"])
                if x0-6<=o[0]<=x1+6 and abs(o[1]-y)<8: gone.add(tuple(o)); e.remove(); hit+=1
            elif e["school_glass"]=="1":
                v=np.array([[q.x,q.y,q.z] for s in e.solids for q in s.get_bbox()]); a,b=v.min(0),v.max(0)
                if a[0]>x0-2 and b[0]<x1+2 and abs((a[1]+b[1])/2-y)<8 and a[2]<110: e.remove()
        assert hit,("no door leaf at",x0,y)
near=lambda p,x0,x1,y:x0-3<=(p[2][0]+p[3][0])/2<=x1+3 and abs((p[2][1]+p[3][1])/2-y)<10 and "/door_leaf_" in p[4]
Pd=[p for p in P if not any(near(p,*d[:3]) for ds in DOORS.values() for d in ds)]; print("door leaves taken out: collision pieces",len(P)-len(Pd))
def glass_gone(b):                                            # glass that stood in those leaves
    s=b[4]; a,c=b[2],b[3]; return any(a[0]>x0-2 and c[0]<x1+2 and abs((a[1]+c[1])/2-y)<8 and 32<a[2]<110 and c[1]-a[1]<3 for ds in DOORS.values() for x0,x1,y,_ in ds)
Bo=[b for b in B if not glass_gone(b)]; G=W.Fine(Pd,lo,hi,W.Fine(Bo,lo,hi)); seal=[(np.array([[1.,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]),np.array([x1,-x0,y+3,-(y-3),150,-30.]),np.array([x0,y-3,30.]),np.array([x1,y+3,150.]),"") for ds in DOORS.values() for x0,x1,y,_ in ds]
Gs=W.Fine(seal,lo,hi,G); cell=lambda p:tuple(((np.array(p,float)-lo)/[4,4,8]).round().astype(int)); spawns={2:[],3:[]}
for t,ds in DOORS.items():
    for n,(x0,x1,y,inn) in enumerate(ds):
        R,bad=Gs.flood([(*inn,34)]); assert not bad,("cannot stand just inside",inn); q=np.argwhere(R); a=q.min(0)*[4,4,8]+lo; b=q.max(0)*[4,4,8]+lo; print("team",t,"spawn room",n,"floor",a.round(),b.round(),"standing places",len(q))
        assert (b-a)[:2].max()<1300,"the spawn room leaks"
        ya,yb=a[1]-25,b[1]+25; ya,yb=(max(ya,y+1),yb) if inn[1]>y else (ya,min(yb,y-1)); ra,rb=(float(a[0]-25),float(ya),30.),(float(b[0]+25),float(yb),190.)       # the whole room, up to its door
        brushent("func_respawnroom",ra,rb,"TOOLS/TOOLSTRIGGER",TeamNum=t,targetname=f"respawnroom_{NAME[t]}_{n}",StartDisabled=0)
        brushent("func_respawnroomvisualizer",(x0,y-1,32),(x1,y+1,144 if x1-x0<60 else 126),"OVERLAYS/NO_ENTRY",respawnroomname=f"respawnroom_{NAME[t]}_{n}",solid_to_enemies=1,spawnflags=2,Solidity=1,StartDisabled=0,disableshadows=1,renderamt=255,rendercolor="255 255 255")
        for e in vmf.entities:                                # windows of a spawn room stay whole
            if e["school_glass"]!="1": continue
            v=np.array([[c.x,c.y,c.z] for s in e.solids for c in s.get_bbox()]); va,vb=v.min(0),v.max(0)
            if va[0]>ra[0]-16 and vb[0]<rb[0]+16 and va[1]>ra[1]-16 and vb[1]<rb[1]+16:
                e["classname"]="func_detail"
                for key in("school_glass","material","health","propdata","spawnflags","minhealthdmg","explodemagnitude","nodamageforces","PerformanceMode","disableshadows","origin"): del e[key]
        floor=R[:,:,:8].any(2); F=np.argwhere(floor)*4.+[lo[0],lo[1]]; mid=np.array([(x0+x1)/2,y]); inw=np.sign(inn[1]-y)
        def roomy(p,r):                                       # free floor all round, r units each way
            i,j,_=cell((*p,32)); k=int(r/4); s=floor[i-k:i+k+1,j-k:j+k+1]; return s.size and s.all()
        # resupply locker: against a wall that has clear floor before it, near the door but not in front of it
        best=None
        for p in F:
            if not(90<np.hypot(*(p-mid))<460) or (best and np.hypot(*(p-mid))>=best[0]) or not roomy(p,16): continue
            for yaw,d in((0,(1,0)),(90,(0,1)),(180,(-1,0)),(270,(0,-1))):
                back=p-np.array(d)*24.; i,j,_=cell((*back,32)); ahead=p+np.array(d)*40.; i2,j2,_=cell((*ahead,32))
                side=np.array([d[1],d[0]]); ok=not floor[i,j] and floor[i2,j2] and all(not floor[cell((*(back+side*s),32))[:2]] and floor[cell((*(ahead+side*s),32))[:2]] for s in(-24,24))
                if ok and (best is None or np.hypot(*(p-mid))<best[0]): best=(np.hypot(*(p-mid)),p,yaw,np.array(d))
        assert best,"no wall for a locker"; _,p,yaw,d=best; o=p-d*16.; pn=f"prop_resupply_{NAME[t]}_{n}"
        ent("prop_dynamic",(*o,33),model="models/props_gameplay/resupply_locker.mdl",targetname=pn,angles=f"0 {yaw} 0",solid=6,disableshadows=1,fademindist=-1,MinAnimTime=5,MaxAnimTime=10,modelscale="1.0")
        c1=o-np.abs(d[::-1])*42; c2=o+np.abs(d[::-1])*42+d*84; la,lb=np.minimum(c1,c2),np.maximum(c1,c2); brushent("func_regenerate",(*la,33),(*lb,137),"TOOLS/TOOLSTRIGGER",TeamNum=t,associatedmodel=pn,StartDisabled=0)
        have=[]                                               # spawn points: 8 a room, spread out, clear of furniture and locker, looking at the door
        cand=sorted((p for p in F[::3] if roomy(p,8) and np.hypot(*(p-mid))>84 and np.hypot(*(p-o))>84),key=lambda p:np.hypot(*(p-mid)))
        for gap in(84,72,62,54):
            for p in cand:
                if len(have)<16//len(ds) and all(np.abs(p-q).max()>=gap for q in have): have.append(p)
        assert len(have)==16//len(ds),("only",len(have),"spawns fit")
        for p in have:
            yw=round(np.degrees(np.arctan2(*(mid-p)[::-1]))/45)*45; ent("info_player_teamspawn",(*p,35),TeamNum=t,angles=f"0 {yw} 0",StartDisabled=0,spawnflags=511); spawns[t].append((*p,34.))
# ---- the three points ----
from scipy.sparse.csgraph import dijkstra
GR,X,I,land=G.graph()
def at(p):
    i,j,k=cell(p); best=None
    for r in range(0,16):
        for a in range(i-r,i+r+1):
            for b in range(j-r,j+r+1):
                if max(abs(a-i),abs(b-j))==r:
                    z=[z for z in range(0,G.n[2]) if land[a,b,z]==z]
                    if z: q=min(z,key=lambda q:abs(q-k)); return int(I[a,b,q]),q*8+lo[2]
    raise SystemExit(("nowhere to stand near",p))
D={t:dijkstra(GR,indices=[at(p)[0] for p in spawns[t][::4]],unweighted=True,min_only=True)*4 for t in spawns}
def clear_spot(x,y,r=72,reach=170):
    """nearest place to x,y with r units of free level floor round it"""
    c=[]
    for a in range(-reach,reach+1,8):
        for b in range(-reach,reach+1,8):
            i,j,_=cell((x+a,y+b,0)); k=int(r/4); s=land[i-k:i+k+1:3,j-k:j+k+1:3,3]
            if s.min()>=0 and s.max()==s.min(): c.append((np.hypot(a,b),x+a,y+b))
    return min(c)[1:] if c else None
ca=clear_spot(410,-4400); cb=clear_spot(410,144); print("clear places: front",ca,"back",cb); assert ca and cb
if abs(ca[0]-cb[0])<60 and abs(cb[1]-ca[1]-4544)<60:            # the same place in both courtyards if it is clear in both
    for u in(ca,(cb[0],cb[1]-4544)):
        if clear_spot(u[0],u[1],72,0) and clear_spot(u[0],u[1]+4544,72,0): ca,cb=u,(u[0],u[1]+4544); break
PT=[(*ca,at((*ca,20))[1]),(620,-2180,at((620,-2180,4))[1]),(*cb,at((*cb,20))[1])]; d=lambda t,p:float(D[t][at((p[0],p[1],p[2]+2))[0]])
# the middle was at (200,-1908) until a1; with the library's back doors open (note 125) BLU had a short cut there, 4096 against 5532
TX=["the Front Courtyard","the Library Yard","the Back Courtyard"]; H="models/effects/cappoint_hologram.mdl"; IC="sprites/obj_icons/icon_"
for i,(x,y,z) in enumerate(PT): print(TX[i],(x,y,z),"walk red",round(d(2,PT[i])),"blu",round(d(3,PT[i])))
home,away=(d(2,PT[0]),d(3,PT[2])),(d(2,PT[1]),d(3,PT[1])); assert all(np.isfinite(home+away)); assert abs(away[0]-away[1])/max(away)<.12 and abs(home[0]-home[1])/max(home)<.25,"the two ends are not a fair match"
for i,(x,y,z) in enumerate(PT):
    own=(2,0,3)[i]; prev={}
    if i==0: prev={"team_previouspoint_3_0":"control_point_2"}
    if i==1: prev={"team_previouspoint_2_0":"control_point_1","team_previouspoint_3_0":"control_point_3"}
    if i==2: prev={"team_previouspoint_2_0":"control_point_2"}
    ent("team_control_point",(x,y,z),targetname=f"control_point_{i+1}",angles="0 0 0",point_index=i,point_group=0,point_default_owner=own,point_start_locked=0,point_printname=TX[i],point_warn_on_cap=0 if i==1 else 1,point_warn_sound="ControlPoint.CaptureWarn",random_owner_on_restart=0,spawnflags=4,
        team_model_0=H,team_model_2=H,team_model_3=H,team_bodygroup_0=3,team_bodygroup_2=1,team_bodygroup_3=1,team_icon_0=IC+"obj_neutral",team_icon_2=IC+"obj_red",team_icon_3=IC+"obj_blu",team_timedpoints_2=0,team_timedpoints_3=0,**prev)
    if i!=1: ent("prop_dynamic",(x,y,z),targetname=f"prop_cap_{i+1}",model="models/props_gameplay/cap_point_base.mdl",solid=6,skin={2:1,0:0,3:2}[own],angles="0 0 0",disableshadows=1,modelscale="1.0",MinAnimTime=5,MaxAnimTime=10)
    w,h=(150,66) if i==1 else (80,80); cap=brushent("trigger_capture_area",(x-w,y-h,z),(x+w,y+h,z+128),"TOOLS/TOOLSTRIGGER",targetname=f"capture_area_{i+1}",area_cap_point=f"control_point_{i+1}",area_time_to_cap=6 if i==1 else 3,StartDisabled=0,team_cancap_2=1,team_cancap_3=1,team_numcap_2=1,team_numcap_3=1,team_startcap_2=1,team_startcap_3=1,team_spawn_2=0,team_spawn_3=0)
    for a,skin in(("OnCapTeam1",1),("OnCapTeam2",2)):
        if i!=1: cap.add_out(Output(a,f"prop_cap_{i+1}","Skin",str(skin)))
        cap.add_out(Output(a,"round_timer","AddTime","180"))
x,y,_=PT[1]
ent("team_control_point_master",(x,y,400),targetname="master_control_point",caplayout="0 1 2",team_base_icon_2=IC+"base_red",team_base_icon_3=IC+"base_blu",switch_teams=0,StartDisabled=0,score_style=0,play_all_rounds=0,partial_cap_points_rate=0,cpm_restrict_team_cap_win=0,custom_position_x=-1,custom_position_y=-1)
ent("tf_gamerules",(x+64,y,400),targetname="tf_gamerules",hud_type=0,ctf_overtime=1)
tm=ent("team_round_timer",(x+32,y,400),targetname="round_timer",timer_length=600,max_length=600,setup_length=0,start_paused=0,StartDisabled=0,show_time_remaining=1,show_in_hud=1,auto_countdown=1,reset_time=1); tm.add_out(Output("OnFinished","stalemate","RoundWin"))
ent("game_round_win",(x+48,y,400),targetname="stalemate",TeamNum=0,force_map_reset=1,switch_teams=0)
au=ent("logic_auto",(x+96,y,400),spawnflags=0)
for t,g in(("Blue","Capture all three points: start with the library yard"),("Red","Capture all three points: start with the library yard")): au.add_out(Output("OnMapSpawn","tf_gamerules",f"Set{t}TeamGoalString",g),Output("OnMapSpawn","tf_gamerules",f"Set{t}TeamRespawnWaveTime","6"))
for (x,y,z),yaw in zip(PT,(90,30,270)): ent("info_observer_point",(x-420,y-260,z+260),angles="25 32 0",defaultwelcome=int(yaw==30),fov=75,TeamNum=0,StartDisabled=0)
# ---- pickups: the middle set of the King of the Hill version, and the same set at both ends ----
def kit(x,y,z,size):
    i,zz=at((x,y,z+2)); r,b=float(D[2][i]),float(D[3][i]); print("pickup",size,(x,y,zz),"red",round(r) if np.isfinite(r) else r,"blu",round(b) if np.isfinite(b) else b); assert np.isfinite(r) and np.isfinite(b),"out of reach"
    for c,dx in(("item_healthkit_",-24),("item_ammopack_",24)): ent(c+size,(x+dx,y,zz+4),TeamNum=0,StartDisabled=0,AutoMaterialize=1,fademindist=-1,angles="0 0 0")
for q in((-880,-1908,0,"medium"),(1280,-1908,0,"medium"),(184,-1144,32,"small"),(184,-2560,0,"small")): kit(*q)
def ground(x,y):
    i,z=at((x,y,2)); return z<40 and np.isfinite(D[2][i]) and np.isfinite(D[3][i]) and np.hypot(X[i][0]*4+lo[0]-x,X[i][1]*4+lo[1]-y)<24
for x,y in((1560,-4300),(-740,-4100)):                        # one each side of both blocks, at the same place in each
    s=min(((a,b) for a in range(-240,241,40) for b in range(-400,401,40) if all(ground(x+a+k,y+b+v) for k in(-32,-16,0,16,32) for v in(0,4544))),key=lambda s:np.hypot(*s),default=None); assert s,("no matching ground near",x,y)
    for dy in(0,4544): kit(x+s[0],y+s[1]+dy,0,"small")
with open(OUT,"w") as f: vmf.export(f,inc_version=False)
print("3 control points, 32 spawns, written",OUT)
