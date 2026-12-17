"""tf2_the.vmf -> koth_the_a1.vmf : adds KOTH logic (modelled on koth_viaduct), spawn rooms, cover, pickups."""
from walk import *; import scipy.ndimage as nd
from srctools import Vec, Output, Entity, VMF
import sys; SRC,OUT=sys.argv[1:3]
vmf,B=brushes(SRC)
for e in list(vmf.entities):
    if e["classname"] in("info_player_teamspawn","info_target"): e.remove()
    # widen RED's 64u doorway to 96u, and open up the 88u-high header over BLU's forecourt gate
    elif e["classname"]=="func_detail":
        for s in e.solids:
            lo,hi=s.get_bbox(); k=[round(x) for x in(*lo,*hi)]
            if k in([2528,-1647,0,2560,-1631,128],[-2288,-1304,88,-2272,-1196,128]): print("removed",k); e.remove()
L,G=vmf.create_visgroup("KOTH logic and spawns",(255,200,0)),vmf.create_visgroup("KOTH greybox",(255,120,0))
def ent(c,o=None,**k):
    e=vmf.create_ent(c,**{a:str(b) for a,b in k.items()}); e.visgroup_ids.add(L.id)
    if o is not None: e["origin"]=" ".join("%g"%round(float(x),2) for x in o)
    return e
def prism(a,b,mat): return vmf.make_prism(Vec(*a),Vec(*b),mat=mat).solid
def wall(a,b,mat="WOOD/WOOD_WALL002",detail=False):
    s=prism(a,b,mat); s.visgroup_ids.add(G.id)
    if detail: e=vmf.create_ent("func_detail"); e.solids.append(s); e.visgroup_ids.add(G.id)
    else: vmf.add_brush(s)
def brushent(c,a,b,mat,**k): e=ent(c,[(x+y)/2 for x,y in zip(a,b)],**k); s=prism(a,b,mat); s.visgroup_ids.add(L.id); e.solids.append(s); return e
# ---- BLU spawn room (was an open yard) ----
# its piers, dividing wall and roof are in the CS2 map itself since December 2026: school_14_wings.changing


# ---- rooms, doors, lockers ----
ROOM={2:((2528,-2640,32),(3424,-1640,368)),3:((-2896,-1988,0),(-2472,-1184,192))}
DOOR={2:[((2896,-2641,32),(3056,-2639,128)),((2528,-1640,32),(2624,-1638,128))],3:[((-2473,-1764,0),(-2471,-1636,128)),((-2473,-1536,0),(-2471,-1408,128))]}
LOCK={2:[((2780,-2616,32),90),((3180,-2616,32),90)],3:[((-2879,-1860,0),0),((-2879,-1310,0),0)]}
GRID={2:([2880,2960,3040,3120],[-2360,-2260,-2160,-2060],34,180),3:([-2780,-2710,-2640,-2570],[-1740,-1640,-1540,-1440],2,0)}
for t,n in((2,"red"),(3,"blue")):
    brushent("func_respawnroom",*ROOM[t],"TOOLS/TOOLSTRIGGER",TeamNum=t,targetname="respawnroom_"+n,StartDisabled=0)
    for d in DOOR[t]: brushent("func_respawnroomvisualizer",*d,"OVERLAYS/NO_ENTRY",respawnroomname="respawnroom_"+n,solid_to_enemies=1,spawnflags=2,Solidity=1,StartDisabled=0,disableshadows=1,renderamt=255,rendercolor="255 255 255")
    for i,(o,yaw) in enumerate(LOCK[t],1):
        p="prop_resupply_%s_%d"%(n,i); ent("prop_dynamic",o,model="models/props_gameplay/resupply_locker.mdl",targetname=p,angles="0 %d 0"%yaw,solid=6,disableshadows=1,fademindist=-1,MinAnimTime=5,MaxAnimTime=10,modelscale="1.0")
        x,y,z=o; a,b=((x-40,y,z),(x+40,y+88,z+104)) if yaw==90 else ((x,y-40,z),(x+88,y+40,z+104))
        brushent("func_regenerate",a,b,"TOOLS/TOOLSTRIGGER",TeamNum=t,associatedmodel=p,StartDisabled=0)
    xs,ys,z,yaw=GRID[t]
    for x in xs:
        for y in ys: ent("info_player_teamspawn",(x,y,z),TeamNum=t,angles="0 %d 0"%yaw,StartDisabled=0,spawnflags=511)
# ---- pick the fair point on y=-2200 ----
vmf.export(open(OUT,"w"),inc_version=False); _,B=brushes(OUT); lo,hi=(-3400,-5000,-16),(4200,700,304); g=Grid(B,lo,hi)
sp={t:[(x,y,GRID[t][2]) for x in GRID[t][0] for y in GRID[t][1]] for t in(2,3)}
cen={t:[tuple(np.mean(sp[t],0))] for t in sp}; D={t:g.dist(cen[t]) for t in sp}
at=lambda t,p:float(D[t][g.near(p)]); Y=-2200; SCHOOL="school" in SRC
PX=min(range(-200,600,8),key=lambda x:abs(at(2,(x,Y,2))-at(3,(x,Y,2)))); print("fair x",PX,"red",round(at(2,(PX,Y,2))),"blu",round(at(3,(PX,Y,2))))
if SCHOOL:
    PX,Y=200,-1908; r_,b_=at(2,(PX,Y,2)),at(3,(PX,Y,2))
    if not abs(r_-b_)/max(r_,b_)<.10:                       # shut rooms changed the routes: move the point along the courtyard until it is fair again
        PX=min(range(-200,600,8),key=lambda x:abs(at(2,(x,Y,2))-at(3,(x,Y,2)))); r_,b_=at(2,(PX,Y,2)),at(3,(PX,Y,2)); print("point moved to x",PX)
    print("point: red",round(r_),"blu",round(b_)); assert abs(r_-b_)/max(r_,b_)<.10, "control point unfair"
# ---- control point ----
H="models/effects/cappoint_hologram.mdl"; I="sprites/obj_icons/icon_"
ent("team_control_point",(PX,Y,0),targetname="control_point_1",angles="0 0 0",point_index=0,point_group=0,point_default_owner=0,point_start_locked=0,point_printname="the Courtyard",point_warn_on_cap=0,point_warn_sound="ControlPoint.CaptureWarn",random_owner_on_restart=0,spawnflags=4,
    team_model_0=H,team_model_2=H,team_model_3=H,team_bodygroup_0=3,team_bodygroup_2=1,team_bodygroup_3=1,team_icon_0=I+"obj_neutral",team_icon_2=I+"obj_red",team_icon_3=I+"obj_blu",team_timedpoints_2=0,team_timedpoints_3=0)
SCHOOL or ent("prop_dynamic",(PX,Y,0),targetname="prop_cap_1",model="models/props_gameplay/cap_point_base.mdl",solid=6,skin=0,angles="0 0 0",disableshadows=1,modelscale="1.0",MinAnimTime=5,MaxAnimTime=10)
W,H=(150,66) if SCHOOL else (128,128); cap=brushent("trigger_capture_area",(PX-W,Y-H,0),(PX+W,Y+H,128),"TOOLS/TOOLSTRIGGER",targetname="capture_area_1",area_cap_point="control_point_1",area_time_to_cap=3,StartDisabled=0,team_cancap_2=1,team_cancap_3=1,team_numcap_2=2,team_numcap_3=2,team_startcap_2=1,team_startcap_3=1,team_spawn_2=0,team_spawn_3=0)
for a,skin,fast,slow,own in(("OnCapTeam1",1,"Blue","Red","Red"),("OnCapTeam2",2,"Red","Blue","Blue")):
    if not SCHOOL: cap.add_out(Output(a,"prop_cap_1","Skin",str(skin)))
    cap.add_out(Output(a,"tf_gamerules","Set%sTeamRespawnWaveTime"%fast,"4"),Output(a,"tf_gamerules","Set%sTeamRespawnWaveTime"%slow,"8"),Output(a,"tf_gamerules","Set%sKothClockActive"%own))
ent("team_control_point_master",(PX,Y,400),targetname="master_control_point",team_base_icon_2=I+"base_red",team_base_icon_3=I+"base_blu",switch_teams=0,StartDisabled=0,score_style=0,play_all_rounds=0,partial_cap_points_rate=0,cpm_restrict_team_cap_win=0,custom_position_x=-1,custom_position_y=-1)
ent("tf_logic_koth",(PX+32,Y,400),targetname="tf_logic_koth",timer_length=180,unlock_point=30)
ent("tf_gamerules",(PX+64,Y,400),targetname="tf_gamerules",hud_type=0,ctf_overtime=1)
au=ent("logic_auto",(PX+96,Y,400),spawnflags=1)
for t in("Blue","Red"): au.add_out(Output("OnMapSpawn","tf_gamerules","Set%sTeamGoalString"%t,"#koth_setup_goal"),Output("OnMapSpawn","tf_gamerules","Set%sTeamRespawnWaveTime"%t,"6"))
ent("info_observer_point",(PX-700,Y-380,420),angles="25 30 0",defaultwelcome=1,fov=75,TeamNum=0,StartDisabled=0)
# ---- cover: same shape rotated 180 degrees about the point, so neither team is favoured ----
def pair(x0,y0,x1,y1,h,mat):
    wall((PX+x0,Y+y0,0),(PX+x1,Y+y1,h),mat,True); wall((PX-x1,Y-y1,0),(PX-x0,Y-y0,h),mat,True)
if not SCHOOL: pair(-348,-200,-252,-104,64,"DEV/DEV_MEASUREGENERIC01B"); pair(-656,-250,-624,90,160,"DEV/DEV_MEASUREGENERIC01B")
# ---- pickups ----
def kit(x,y,z,size="medium"):
    for c,dx in(("item_healthkit_",-24),("item_ammopack_",24)): ent(c+size,(x+dx,y,z+4),TeamNum=0,StartDisabled=0,AutoMaterialize=1,fademindist=-1,angles="0 0 0")
for x,y,z in((PX-(1080 if SCHOOL else 1000),Y,0),(PX+(1080 if SCHOOL else 1000),Y,0),(-400,-3250,32),(184,-1144,32)): kit(x,y,z); print("pickup",x,y,"red",round(at(2,(x,y,z))),"blu",round(at(3,(x,y,z))))
vmf.export(open(OUT,"w"),inc_version=False)
# ---- verify on the finished file ----
fin,B=brushes(OUT); g=Grid(B,lo,hi); D={t:g.dist(cen[t]) for t in sp}
print("FINAL walk: red",round(float(D[2][g.near((PX-60,Y+140,2))])),"blu",round(float(D[3][g.near((PX-60,Y+140,2))])),"| centre",round(at(2,(PX,Y,2))),round(at(3,(PX,Y,2))))
class V: pass
for t in sp:                                   # seal the doors: can you get out any other way?
    h=Grid.__new__(Grid); h.lo,h.n,h.S=g.lo,g.n,g.S.copy(); h.stand=g.stand.copy()
    for a,b in DOOR[t]: i,j=h.cell(np.array(a)-[8,8,0]),h.cell(np.array(b)+[8,8,0]); h.stand[i[0]:j[0]+1,i[1]:j[1]+1,:]=False
    r=np.argwhere(np.isfinite(h.dist(cen[t])))*[8,8,8]+h.lo; print("team",t,"spawn region with doors shut:",r.min(0),r.max(0))
F=g.S.copy()
for ax in(0,1): F=nd.maximum_filter1d(F.astype(np.uint8),13,axis=ax)>0
cs=np.cumsum(np.pad(F,[(0,0),(0,0),(1,10)]).astype(np.int32),axis=2); up=(cs[:,:,10:10+g.n[2]]-cs[:,:,:g.n[2]])>0; bl=np.zeros_like(F); bl[:,:,1:]=F[:,:,:-1]; bl[:,:,0]=True
w=Grid.__new__(Grid); w.lo,w.n,w.S,w.stand=g.lo,g.n,F,~up&bl; d=w.dist([(PX,Y,2)])
print("~96u-wide routes: red",d[w.near(cen[2][0])],"blu",d[w.near(cen[3][0])])
