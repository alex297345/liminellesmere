"""The photographic look, map-wide (user, 2026-12-19: street-front trial, then "keep this look and extend it"; ideas and state: docs/photoreal_todo.md). Switch: LOOK in look.py.
1. Scanned real surfaces: look.py + build_textures.py, per texture, both games. Nothing to do here.
2. Dirt and wear as overlays (make_decal_textures.py), CS2 only so far (vmap2vmf.py leaves them out): on the road gutter lines, grit, damp stains, sealed cracks, oil, tyre marks at the driveways;
   in the school stains, oil and cracks scattered over every asphalt area, and leaves under the broadleaf trees.
3. A photographed sky that also lights the map, a softer and slightly warm sun (CS2).
4. Light haze in the distance, and exposure that adapts between outdoors and indoors (CS2)."""
import math, random, numpy as np
from look import LOOK
TEST=False
def ent(M,classname,origin,angles=(0,0,0),**kv):
    """a new point entity with exactly these keyvalues"""
    t=next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="light_rect"); e=M.clone(t); p=e["entity_properties"]; s=next(iter(p.a.values()))[0]
    for k in list(p.a): del p.a[k]
    for k,x in dict(classname=classname,**kv).items(): p.a[k]=[s,str(x)]
    e["origin"]=tuple(map(float,origin)); e["angles"]=tuple(map(float,angles)); e["scales"]=(1.,1.,1.); M.count("added "+classname); return e
def decal(M,mat,cx,cy,w,h,yaw=0,z=.6,ur=1.):
    """one flat overlay face w x h, centred, turned by yaw; the picture fills it once (ur times along its length)"""
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); P=[(cx+c*a*w/2-s*b*h/2,cy+s*a*w/2+c*b*h/2,z) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; uv=[(0,1),(ur,1),(ur,0),(0,0)]
    m=M.sheet(P,mat,max(w,h)); d=m["meshData"]; T=M.st(m,"faceVertexData","texcoord")["data"]
    for k,v in enumerate(d["edgeVertexIndices"]): T[d["edgeVertexDataIndices"][k]]=tuple(map(float,uv[v]))
    M.count("overlays"); return m
def build(M):
    if not LOOK: return
    r=random.Random(21)
    # ---- 1. scanned materials: map-wide since the user kept the look; look.py + build_textures.py do it per texture, nothing to do here ----
    # ---- 2. dirt and wear ----
    N0,S0,X0,X1=-7840,-7170,-10700,5750                                  # the seal: north and south edges, east and west ends
    x=X0
    while x<X1:                                                          # dark line and grit in both gutters
        L=min(r.uniform(700,1100),X1-x)
        if x>-2900: decal(M,"decal_gutter",x+L/2,N0+34,L,68,180,ur=L/512)
        decal(M,"decal_gutter",x+L/2,S0-34,L,68,0,ur=L/512); decal(M,"decal_grit",x+L/2,(N0+50) if r.random()<.5 else (S0-50),L,100,180 if r.random()<.5 else 0,ur=L/700); x+=L
    for k in range(70):                                                  # damp patches, mostly near the edges
        y=r.choice((N0+r.uniform(60,200),S0-r.uniform(60,200),r.uniform(N0+150,S0-150))); w=r.uniform(170,460); decal(M,"decal_stain_"+r.choice("abc"),r.uniform(X0,X1),y,w,w*r.uniform(.6,1),r.uniform(0,360),z=.7)
    for k in range(34):                                                  # cracks sealed with bitumen, mostly along the road
        L=r.uniform(260,560); decal(M,"decal_crack",r.uniform(X0+400,X1-400),r.uniform(N0+90,S0-90),L,L/4,r.choice((0,0,0,180,r.uniform(-25,25),90+r.uniform(-20,20))),z=.8)
    cars=[e["origin"] for e in M.ids.values() if e.type=="CMapEntity" and "/car_" in e["entity_properties"].get("model","")]
    for c in cars:                                                       # oil under and beside the parked cars
        for k in range(2): w=r.uniform(50,110); decal(M,"decal_oil",c[0]+r.uniform(-60,60),c[1]+r.uniform(-150,150),w,w,r.uniform(0,360),z=.9)
    for k in range(26): w=r.uniform(40,90); decal(M,"decal_oil",r.uniform(X0,X1),r.choice((-7660,-7330))+r.uniform(-40,40),w,w,r.uniform(0,360),z=.9)        # and drips along the lanes
    for cx,a in((-2905,0),(-3157,180),(2850,0),(2700,180),(1480,0)): decal(M,"decal_tyre",cx,S0-150,230,460,a+r.uniform(-8,8),z=.75)                  # where cars turn in and out
    trees=[e["origin"] for e in M.ids.values() if e.type=="CMapEntity" and "/tree_" in (m_:=e["entity_properties"].get("model","")) and not any(k in m_ for k in("conifer","redwood","cabbage","young")) and -7160<e["origin"][1]<5300 and abs(e["origin"][2])<3 and -3400<e["origin"][0]<5650]
    for t in trees: w=r.uniform(300,460); decal(M,"decal_leaves",t[0]+r.uniform(-40,40),t[1]+r.uniform(-40,40),w,w,r.uniform(0,360),z=2.6 if abs(t[2])>.5 else 1.5)
    # the school's own asphalt (car parks, courts, yards): stains, oil and a few cracks, more on bigger areas. One under a building or a lawn is simply hidden
    na=0
    for e in list(M.ids.values()):
        if e.type!="CMapMesh" or "materials/shared/asphalt.vmat" not in e["meshData"]["materials"]: continue
        v=M.verts(e); lo,hi=v.min(0),v.max(0)
        if hi[1]<=S0+40 or abs(hi[2])>1 or (hi[0]-lo[0])*(hi[1]-lo[1])<2e5: continue
        for k in range(min(46,int((hi[0]-lo[0])*(hi[1]-lo[1])/420**2))):
            x,y=r.uniform(lo[0]+120,hi[0]-120),r.uniform(max(lo[1],S0)+120,hi[1]-120); q=r.random(); na+=1
            if q<.68: w=r.uniform(150,420); decal(M,"decal_stain_"+r.choice("abc"),x,y,w,w*r.uniform(.6,1),r.uniform(0,360),z=.7)
            elif q<.86: w=r.uniform(40,100); decal(M,"decal_oil",x,y,w,w,r.uniform(0,360),z=.9)
            else: L=r.uniform(220,480); decal(M,"decal_crack",x,y,L,L/4,r.uniform(0,360),z=.8)
    M.count("overlays on the school's asphalt",na)
    M.count("trees with leaves under them",len(trees))
    if TEST:                                                             # four overlays side by side on the road in front of spot B, to check a new overlay recipe (shots_look.py view x_overlay_test)
        for k,n_ in enumerate(("decal_oil","decal_stain_a","decal_leaves","decal_crack")): decal(M,n_,-1100+k*240,-7440,200,200,0,z=1.)
    # ---- 3. sky and sun ----
    sky=next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="env_sky"); p=sky["entity_properties"]; p["skyname"]="materials/shared/sky_trial.vmat"; p["targetname"]="sky"; p["brightnessscale"]="1.0"; sky["angles"]=(0.,109.,0.)       # turned so the sky's bright patch sits where the map's sun is (north-east)
    sun=next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="light_environment"); p=sun["entity_properties"]
    for k,v in dict(skytexture="sky",skytexturescale="1.0",color="255 246 230",brightness="1.0",angulardiameter="3.0",skyambientbounce="66 72 52").items(): p[k]=v
    M.count("sky and sun set")
    # ---- 4. haze and exposure ----
    ent(M,"env_gradient_fog",(700,-6500,300),targetname="",fogcolor="196 206 216",fogstrength="1.0",fogmaxopacity="0.36",fogstart="700.0",fogend="15000.0",fogfalloffexponent="1.4",heightfog="1",fogstartheight="250.0",fogendheight="2600.0",fogverticalexponent="1.5",fadetime="1.0",farz="-1.0",StartDisabled="0")
    b=M.box((560,-6600,200),(660,-6500,300),"asphalt"); b["meshData"]["materials"]=["materials/tools/toolstrigger.vmat"]
    M.brush_entity([b["nodeID"]],"post_processing_volume",postprocessing="",master="1",minexposure="0.8",maxexposure="1.5",enableexposure="1",exposurespeedup="1.5",exposurespeeddown="1.5",fadetime="1.0")
    more(M)

# ======== second round (user, 2026-12-19: "do the rest of the ideas from photoreal_todo") ========
SOUND=True      # ambient sounds are Valve's own sound events; they were NOT checked by ear (only that the game loads them)
def quad(M,P,mat,uv,prop=False):
    """one flat face with its own texture coordinates; P anticlockwise seen from the side it faces"""
    m=M.sheet(P,mat,128); d=m["meshData"]; T=M.st(m,"faceVertexData","texcoord")["data"]
    for k,v in enumerate(d["edgeVertexIndices"]): T[d["edgeVertexDataIndices"][k]]=tuple(map(float,uv[v]))
    if prop: d["materials"]=["materials/shared/%s_prop.vmat"%mat]       # the cut-out version of the texture
    return m
def more(M):
    from look import LOOK
    if not LOOK: return
    r=random.Random(22); E=[e for e in M.ids.values() if e.type=="CMapEntity"]; mdl=lambda e:e["entity_properties"].get("model","")
    # ---- 12. water: Valve's own water (materials/liquids/overpasswater.vmat) was tried on the ponds and came out BLACK (thin slabs, no depth below); the ponds stay on water_still, which mirrors the sky at a low angle ----
    # ---- 3. less repetition: dry and worn patches on every big lawn and field ----
    n=0
    for e in list(M.ids.values()):
        if e.type!="CMapMesh" or "materials/shared/grass_lawn.vmat" not in e["meshData"]["materials"]: continue
        v=M.verts(e); lo,hi=v.min(0),v.max(0); A=(hi[0]-lo[0])*(hi[1]-lo[1])
        if A<4e5 or not -1<hi[2]<2.5: continue
        for k in range(min(70,int(A/900**2)+2)):
            x,y=r.uniform(lo[0]+200,hi[0]-200),r.uniform(lo[1]+200,hi[1]-200); n+=1
            if r.random()<.72: w=r.uniform(420,1300); decal(M,"decal_dry_"+r.choice("ab"),x,y,w,w*r.uniform(.6,1),r.uniform(0,360),z=hi[2]+.5)
            else: w=r.uniform(180,460); decal(M,"decal_worn",x,y,w,w*r.uniform(.6,1),r.uniform(0,360),z=hi[2]+.6)
    M.count("lawn patches",n)
    # ---- 5. nothing stands perfectly straight: poles, signs, lamp posts lean a degree or so; bins and tables are turned a little ----
    n=0
    for e in E:
        m=mdl(e).split("/")[-1][:-5]; a=e["angles"]
        if m in("lamp_post","power_pole","sign_small","sign_parking","bus_stop","tree_young"): e["angles"]=(a[0]+r.uniform(-1.3,1.3),a[1],a[2]+r.uniform(-1.3,1.3)); n+=1
        elif m.startswith(("bin_","wheelie_bin","picnic_table","bench_","rail_bench")): e["angles"]=(a[0],a[1]+r.uniform(-3.5,3.5),a[2]); n+=1
    M.count("things set slightly crooked",n)
    # ---- 10. gutters and downpipes on every pitched-roof wing; 4. a splashed, dirty strip of ground along its walls and moss on the shaded (south, +y) side ----
    ng=0
    for w,s0,s1 in getattr(M,"rooms",[]):
        if type(w).__name__!="Wing" or s1-s0<150: continue
        o=w.over; P=lambda s,t,z:(*w.f(s,t),z)
        for t,tw,sg in((-o-3,-3,1),(w.W+o+3,w.W+3,-1)):
            M.beam(P(s0-10,t,w.eave+5),P(s1+10,t,w.eave+5),6,5,"galvanised"); ng+=1
            for s in(s0+16,s1-16): M.beam(P(s,t,w.eave+2),P(s,tw,w.eave-32),3.5,3.5,"white_paint"); M.beam(P(s,tw,w.eave-32),P(s,tw,2),3.5,3.5,"white_paint")
            a,b=w.f(s0,t-sg*14),w.f(s1,t-sg*14); L=math.hypot(b[0]-a[0],b[1]-a[1]); yaw=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])); q=w.f((s0+s1)/2,t+sg*40); c=((a[0]+b[0])/2,(a[1]+b[1])/2)
            up=(-math.sin(math.radians(yaw)),math.cos(math.radians(yaw)))
            if up[0]*(q[0]-c[0])+up[1]*(q[1]-c[1])<0: yaw+=180                                  # the dark edge of the strip goes against the wall
            decal(M,"decal_gutter",c[0],c[1],L,70,yaw,z=.8,ur=L/512)
            out=(c[0]-q[0],c[1]-q[1])
            if out[1]>abs(out[0]):                                                               # this wall faces south: damp, mossy ground
                for k in range(int(L/260)): p=w.f(s0+r.uniform(0,s1-s0),t-sg*r.uniform(10,60)); z_=r.uniform(110,230); decal(M,"decal_moss",p[0],p[1],z_,z_*r.uniform(.6,1),r.uniform(0,360),z=.9)
    M.count("gutters",ng); import json,paths; json.dump([[*w.f((s0+s1)/2,-w.over-3),w.eave,*w.f((s0+s1)/2,-260)] for w,s0,s1 in getattr(M,"rooms",[]) if type(w).__name__=="Wing" and s1-s0>=150],open(paths.BUILD+"/gutters.json","w"))      # where they are, for pictures
    # ---- 13. the edges of the map: a ragged line of shelter-belt trees in front of each plain dark box ----
    n=0; C=(-2500.,900.)
    for e in list(M.ids.values()):
        if e.type!="CMapMesh" or not all(m.split("/")[-1][:-5] in("leaf_dark","leaf_hedge","leaf_fern") for m in e["meshData"]["materials"]): continue
        v=M.verts(e); lo,hi=v.min(0),v.max(0); dx,dy=hi[0]-lo[0],hi[1]-lo[1]; cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
        if len(v)!=8 or hi[2]-lo[2]<100 or min(dx,dy)>130 or max(dx,dy)<300 or not(cx<-9500 or cx>5600 or cy<-9100 or cy>11500): continue
        z0,z1=lo[2],hi[2]+r.uniform(50,80); u=max(dx,dy)/760; u0=r.random()
        if dx>dy: y=hi[1]+5 if C[1]>cy else lo[1]-5; P=[(lo[0],y,z0),(hi[0],y,z0),(hi[0],y,z1),(lo[0],y,z1)]; P=P if C[1]<cy else [P[1],P[0],P[3],P[2]]
        else: x=hi[0]+5 if C[0]>cx else lo[0]-5; P=[(x,lo[1],z0),(x,hi[1],z0),(x,hi[1],z1),(x,lo[1],z1)]; P=P if C[0]>cx else [P[1],P[0],P[3],P[2]]
        quad(M,P,"treeline",[(u0,1),(u0+u,1),(u0+u,0),(u0,0)],prop=True); n+=1
    M.count("tree lines at the map edge",n)
    # ---- 7. camera effects: Valve's own grade for an overcast park (Overpass) on our master volume ----
    for e in E:
        if e["entity_properties"].get("classname")=="post_processing_volume": e["entity_properties"]["postprocessing"]="lighting/postprocessing/de_overpass_prefab/de_overpass_prefab.vpost"
    # ---- 14. motion and sound ----
    big=[e["origin"] for e in E if "/tree_big" in mdl(e) or "/tree_maple" in mdl(e)]; big=[t for t in big if -3400<t[0]<5600 and -7100<t[1]<5300]; r.shuffle(big)
    for t in big[:10]: ent(M,"info_particle_system",(t[0],t[1],t[2]+190),effect_name="particles/ambient_fx/ambient_leaf_blow_"+r.choice("ensw")+".vpcf",start_active="1",targetname="")
    rooms=[(w,s0,s1) for w,s0,s1 in getattr(M,"rooms",[])]; r.shuffle(rooms)
    for w,s0,s1 in rooms[:10]: ent(M,"info_particle_system",(*w.f((s0+s1)/2,w.W*.3),w.floor+70),effect_name="particles/ambient_fx/dustmotes_64.vpcf",start_active="1",targetname="")
    if SOUND:
        snd=lambda name,p,local=0:ent(M,"snd_event_point",p,targetname="",soundName=name,sourceEntityName="",startOnSpawn="1",toLocalPlayer=str(local),stopOnNew="1",saveAndRestore="0",sourceEntityAttachment="",entityIndexSelection="0")
        snd("militia.Outside.WindAmb",(700,-1500,200),1)
        for t in big[:8]: snd(r.choice(("militia.Birds","overpass.Birds_Distant","militia.CTSpawn.Birds")),(t[0],t[1],t[2]+220))
        for t in big[8:14]: snd("overpass.Park.Tree",(t[0],t[1],t[2]+200))
        for w,s0,s1 in rooms[10:18]: snd("militia.FluorescentLightHum",(*w.f((s0+s1)/2,w.W/2),w.eave-10))
