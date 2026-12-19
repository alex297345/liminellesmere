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
