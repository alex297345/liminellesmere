"""Finishing pass: reflection/light probes, lighting-detail volume, distant tree line, kerb joints, planters that share a wall."""
import math, random
from vmapedit import El
def probe(M,lo,hi,eye,voxel=64,level=0,far=16384,fade=0):
    """env_combined_light_probe_volume: reflections plus light for props and players inside the box. `eye` is where the reflection is photographed."""
    t=next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="light_rect"); e=M.clone(t); p=e["entity_properties"]; s=next(iter(p.a.values()))[0]; v=lambda q:" ".join("%.3f"%x for x in q)
    for k in list(p.a): del p.a[k]
    for k,x in dict(classname="env_combined_light_probe_volume",targetname="",vscripts="",parentname="",parentAttachmentName="",useLocalOffset="0",StartDisabled="0",cubemaptexture="",bakenearz="2.0",bakefarz=far,lightgroup="",moveable="0",lightprobetexture="",box_mins=v([a-b for a,b in zip(lo,eye)]),box_maxs=v([a-b for a,b in zip(hi,eye)]),voxel_size=voxel,flood_fill="1",voxelize="1",light_probe_volume_from_cubemap="0",storage="-1",indoor_outdoor_level=level,edge_fade_dists=v((fade,)*3),clientSideEntity="1").items(): p.a[k]=[s,str(x)]
    e["origin"]=tuple(map(float,eye)); e["angles"]=(0.,0.,0.); e["scales"]=(1.,1.,1.); M.count("added probes"); return e
def build(M):
    # ---- planters in the two courtyards share a wall: pull each end face 1 unit into the neighbour's wall so they stop flickering ----
    P=[(i,M.verts(e)) for i,e in M.ids.items() if e.type=="CMapMesh" and any("carpet001" in m for m in e["meshData"]["materials"])]; todo=set()
    for a,(i,v) in enumerate(P):
        for j,w in P[a+1:]:
            lo=[max(v.min(0)[k],w.min(0)[k]) for k in range(3)]; hi=[min(v.max(0)[k],w.max(0)[k]) for k in range(3)]; o=[b-a_ for a_,b in zip(lo,hi)]
            if min(o)<1: continue
            k=min(range(2),key=lambda q:o[q])
            if abs(o[k]-16)>1: continue
            for q,u in((i,v),(j,w)):
                if abs(u.max(0)[k]-hi[k])<.5 and u.min(0)[k]<lo[k]-1: todo.add((q,k,round(float(hi[k]),3),-1))
                if abs(u.min(0)[k]-lo[k])<.5 and u.max(0)[k]>hi[k]+1: todo.add((q,k,round(float(lo[k]),3),1))
    for q,k,at,d in sorted(todo): M.slide(q,k,at,at+d)
    M.count("planter ends separated",len(todo))
    # ---- far side of the fields: ground to the edge and a shelter belt, instead of a black strip under the sky ----
    M.box((-3352,9000,-8),(5796,12364,0),"grass_lawn",256); r=random.Random(5)
    def belt(a,b,fixed,axis,depth):
        x=a
        while x<b:
            n=min(b,x+r.uniform(420,900)); z=r.uniform(120,230); f0,f1=fixed+r.uniform(0,30),fixed+depth
            M.box(*(((x,f0,-4),(n,f1,z)) if axis==0 else ((f0,x,-4),(f1,n,z))),r.choice(("leaf_hedge","leaf_fern","leaf_dark")),96); x=n
    belt(-10760,5790,12250,0,104); belt(-4300,12250,-10762,1,90); belt(3050,12250,5698,1,92); belt(-7160,-6900,-10762,1,90)      # the ends of the road and the far side: school_20_street.py
    for k in range(34): M.prop(r.choice(("tree_big","tree_conifer","tree_conifer","tree_light")),(-10300+k*480+r.uniform(-130,130),12130+r.uniform(-70,30),0),r.uniform(0,360),bakelighting=0)
    for k in range(30): M.prop(r.choice(("tree_big","tree_conifer","tree_light")),(-10580+r.uniform(-20,90),-3900+k*520+r.uniform(-130,130),0),r.uniform(0,360),bakelighting=0)
    # ---- visibility: CS2 spent 17 of 21 minutes here. Coarser hints (8: 64 unit grid with fewer starting clusters, 9: 256 unit grid above the roofs) take 3 minutes and end with the same 4096 clusters ----
    h=next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="visibility_hint"); o=h["origin"]; v=lambda q:" ".join("%.3f"%x for x in q)
    def hint(e,lo,hi,kind): q=e["entity_properties"]; q["box_mins"]=v([a-b for a,b in zip(lo,o)]); q["box_maxs"]=v([a-b for a,b in zip(hi,o)]); q["hintType"]=str(kind)
    up=M.clone(h); hint(h,(-11400,-11000,-128),(6400,12900,576),8); hint(up,(-11400,-11000,576),(6400,12900,1700),9); M.count("visibility hints",2)
    # ---- lighting detail: only the school grounds get full shadow resolution, not the far fields ----
    b=M.box((-3500,-7300,-24),(5500,5200,420),"asphalt"); b["meshData"]["materials"]=["materials/tools/toolslightmapres.vmat"]; M.count("lighting detail volume")
    # ---- probes: one for everything outdoors, closer ones where the surroundings differ, one per room ----
    probe(M,(-10760,-10390,-16),(5790,12360,1200),(1900,-1500,240),256,0)
    for lo,hi,eye in(((-3400,-7300),(5500,-5500),(700,-6500)),((-2900,-5500),(2000,-1900),(-900,-3000)),((2000,-5500),(5500,-1900),(4700,-3300)),((-1300,-1900),(2450,-1330),(700,-1650)),((1960,-1330),(5500,2400),(3300,1060)),((-3400,2400),(5500,5200),(1500,3900)),((-1400,-800),(-560,2400),(-860,300)),((224,-660),(608,900),(416,200)),((224,-5090),(608,-3900),(416,-4500))):
        probe(M,(*lo,-8),(*hi,400),(*eye,110),96,1,fade=32)
    for lo,hi in(((-560,-1325,32),(1415,-800,176)),((-2464,-1184,0),(-1290,670,400)),((1955,-5004,32),(2766,-4316,176))): probe(M,lo,hi,((lo[0]+hi[0])/2+20,(lo[1]+hi[1])/2+20,lo[2]+70),48,2,4096)
    for w,s0,s1 in getattr(M,"rooms",[]):      # includes the hollowed wings
        a,b=w.f(s0+9,7),w.f(s1-9,w.W-7); lo=(min(a[0],b[0]),min(a[1],b[1]),w.floor); hi=(max(a[0],b[0]),max(a[1],b[1]),w.ridge-8); probe(M,lo,hi,((lo[0]+hi[0])/2+12,(lo[1]+hi[1])/2+12,w.floor+66),48,2,4096)
    for w,a,b,t0,t1 in getattr(M,"roomboxes",[]):      # every room inside the flat-roofed buildings gets its own (docs/photoreal_todo.md item 9): before, a whole building shared one
        dz=-30 if type(w).__name__=="Low" else 0; p,q_=w.f(a+6,t0+3),w.f(b-6,t1-3); lo=(min(p[0],q_[0]),min(p[1],q_[1]),33+dz); hi=(max(p[0],q_[0]),max(p[1],q_[1]),166+dz)
        if min(hi[0]-lo[0],hi[1]-lo[1])>90: probe(M,lo,hi,((lo[0]+hi[0])/2+10,(lo[1]+hi[1])/2+10,lo[2]+66),48,3,4096)
