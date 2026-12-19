"""CS2 .vmap -> TF2 greybox .vmf.  usage: vmap2vmf.py in.vmap out.vmf   (needs bounds.json from bounds.py)"""
import sys, json, glob, re, os, math
from vmapgeo import *
from scipy.spatial import ConvexHull
from tfcontent import texsize, model as tfmodel
from paths import ROOT
SRC,OUT=sys.argv[1:3]
TF="F:/SteamLibrary/steamapps/common/Team Fortress 2/"
# ---------- materials: first regex that matches the CS2 material wins ----------
MATS=[(r"liquids/overpasswater","shared/water_still"),(r"toolsskybox","TOOLS/TOOLSSKYBOX"),(r"wild_grass|woodchip","NATURE/GRASS_01"),(r"dirt_ground|portgravel","NATURE/DIRTGROUND001"),
(r"pipe_metal01a","NATURE/DIRTGROUND001"),(r"baggage_concrete|concrete|conc_d2|sidewalk|cement","CONCRETE/CONCRETEFLOOR003"),(r"cobblestone","CONCRETE/CONCRETEFLOOR008A"),
(r"siding","shared/siding"),(r"italy_roof","METAL/METALROOF005A"),(r"train_s2/roof|corrugated|ground_plate|metal","METAL/METALROOF002A"),
(r"carpet","CONCRETE/FLOOR_CARPET001"),(r"ceiling","PLASTER/PLASTERCEILING003A"),(r"shop_front|plaster|wall\.vmat|reflectivity_90|white","PLASTER/PLASTERWALL003A"),
(r"brick|cinder","BRICK/BRICKWALL001"),(r"wood_planks_clean","shared/planks"),(r"wood|plank","WOOD/WOOD_FLOOR001"),(r".","DEV/DEV_MEASUREGENERIC01B")]
MMP,PMP=ROOT+"/shared/material_map.json",ROOT+"/shared/prop_map.json"
jl=lambda p:json.load(open(p)) if os.path.exists(p) else {}
MM,PM=jl(MMP),jl(PMP); conflicts=0
def tfmat(m):
    """materials/shared/x.vmat maps itself; everything else goes through shared/material_map.json (edit it freely)"""
    if m.startswith("materials/shared/"): return "shared/"+re.sub(r"_prop$","",m[17:-5])       # x_prop.vmat: CS2's cut-out version of texture x (the edge tree lines); TF2 has one material for both
    if m not in MM: MM[m]=next(t for r,t in MATS if re.search(r,m))
    return MM[m]
def uvfit(p,t):
    """world position -> texture coordinate, exactly as stored in the .vmap"""
    g=np.linalg.lstsq(p-p.mean(0),t-t.mean(0),rcond=1e-6)[0]; return g,p.mean(0),t.mean(0)
# ---------- brushes ----------
def clean(p):
    p=np.round(p,3); r=np.round(p); return np.where(np.abs(p-r)<.03,r,p)
def hull(pts, faces=()):
    """convex brush from points; faces=[(unit normal, offset, material)] picks each side's material"""
    pts=np.unique(clean(np.asarray(pts,float)),axis=0)
    try: h=ConvexHull(pts)
    except Exception: return None
    if h.volume<8: return None
    eq=[]
    for e in h.equations:
        if not any(np.dot(e[:3],q[:3])>.99999 and abs(e[3]-q[3])<.06 for q in eq): eq.append(e)
    sides=[]
    for e in eq:
        n,d=e[:3],-e[3]; on=pts[np.abs(pts@n-d)<.07]
        if len(on)<3: return None
        c=on.mean(0); u=on[np.argmax(np.linalg.norm(on-c,axis=1))]-c; u/=np.linalg.norm(u); w=np.cross(n,u)
        on=on[np.argsort(np.arctan2((on-c)@w,(on-c)@u))]                     # CCW from outside
        best=max(((np.linalg.norm(np.cross(on[j]-on[i],on[k]-on[i])),i,j,k) for i in range(len(on)) for j in range(i+1,len(on)) for k in range(j+1,len(on))))
        if best[0]<.5: continue
        a,b,c3=on[best[1]],on[best[2]],on[best[3]]
        ar=sum(np.linalg.norm(np.cross(on[i]-on[0],on[i+1]-on[0])) for i in range(1,len(on)-1))/2
        near=sorted(faces,key=lambda f:-(np.dot(n,f[0])*4-min(abs(f[1]-d),50)/10-min(np.linalg.norm(f[4]-c),5000)/1e5)); f0=near[0] if near and np.dot(n,near[0][0])>.7 else None
        if f0 is not None:
            global conflicts; conflicts+=len({f[2] for f in faces if np.dot(n,f[0])>.999 and abs(f[1]-d)<.1 and np.ptp(pts@np.eye(3),0).max()>0})>1
        sides.append(dict(p=(c3,b,a),n=n,area=ar,poly=on,d=float(d),mat=f0[2] if f0 is not None else None,uv=f0[3] if f0 is not None else None))
    if len(sides)<4: return None
    return dict(sides=sides,mn=pts.min(0),mx=pts.max(0),vol=h.volume)
def clip(poly,n,d,eps=1e-4):
    s=poly@n-d; f,b=[],[]
    for i in range(len(poly)):
        j=(i+1)%len(poly)
        if s[i]>=-eps: f.append(poly[i])
        if s[i]<=eps: b.append(poly[i])
        if (s[i]>eps and s[j]<-eps) or (s[i]<-eps and s[j]>eps):
            x=poly[i]+(poly[j]-poly[i])*(s[i]/(s[i]-s[j])); f.append(x); b.append(x)
    return np.array(f).reshape(-1,3),np.array(b).reshape(-1,3)
def parea(p): return np.linalg.norm(sum((np.cross(p[i]-p[0],p[i+1]-p[0]) for i in range(1,len(p)-1)),np.zeros(3)))/2 if len(p)>2 else 0
def winding(q,tris):
    a,b,c=tris[:,0]-q,tris[:,1]-q,tris[:,2]-q; la,lb,lc=(np.linalg.norm(x,axis=1) for x in(a,b,c))
    return np.arctan2((a*np.cross(b,c)).sum(1),la*lb*lc+(a*b).sum(1)*lc+(b*c).sum(1)*la+(a*c).sum(1)*lb).sum()/(2*np.pi)
def decompose(v,c):
    """split a closed concave solid along its own face planes into convex point sets"""
    polys=[]
    for l,_ in c:
        n=normal(v,l); a=np.linalg.norm(n)
        if a<1e-3: continue
        if np.ptp(v[l]@(n/a))>.05: polys+=[v[[l[0],l[i],l[i+1]]] for i in range(1,len(l)-1)]
        else: polys.append(v[l])
    tris=np.array([[p[0],p[i],p[i+1]] for p in polys for i in range(1,len(p)-1)])
    u=np.concatenate(polys); mn,mx=u.min(0)-1,u.max(0)+1
    def box():
        o=[]
        for ax in range(3):
            for s,val in((1,mx[ax]),(-1,mn[ax])):
                n=np.zeros(3); n[ax]=s; i,j=[k for k in range(3) if k!=ax]; q=[]
                for x,y in((0,0),(1,0),(1,1),(0,1)):
                    p=np.zeros(3); p[ax]=val; p[i]=(mn,mx)[x][i]; p[j]=(mn,mx)[y][j]; q.append(p)
                o.append(np.array(q))
        return o
    out=[]; budget=[4000]
    def rec(cell,ps):
        budget[0]-=1
        if budget[0]<0: raise RuntimeError("too complex")
        pts=np.concatenate(cell); best=None
        for p in ps:
            n=normal(p,list(range(len(p)))); a=np.linalg.norm(n)
            if a<.05: continue
            n=n/a; d=(p@n).mean(); s=pts@n-d
            if s.max()<.05 or s.min()>-.05: continue
            splits=sum(1 for q in ps if (q@n-d).max()>.05 and (q@n-d).min()<-.05)
            k=(splits,-a)
            if best is None or k<best[0]: best=(k,n,d)
        if best is None:
            if winding(pts.mean(0) if len(pts) else pts,tris)>.5: out.append(pts)
            return
        _,n,d=best; sides=[[],[]]; psd=[[],[]]; cut=[]
        for q in cell:
            for i,h in enumerate(clip(q,n,d)):
                if parea(h)>1e-6: sides[i].append(h)
            s=q@n-d
            cut+= [x for h in clip(q,n,d) for x in h if abs(x@n-d)<1e-3]
        cut=np.unique(np.round(cut,5),axis=0)
        if len(cut)>=3:
            cc=cut.mean(0); r=max((x-cc for x in cut),key=np.linalg.norm); r=r/np.linalg.norm(r); w=np.cross(n,r)
            cap=cut[np.argsort(np.arctan2((cut-cc)@w,(cut-cc)@r))]; sides[0].append(cap); sides[1].append(cap)
        for q in ps:
            for i,h in enumerate(clip(q,n,d)):
                if parea(h)>.02 and np.abs(h@n-d).max()>.05: psd[i].append(h)
        for i in(0,1):
            if len(sides[i])>=4: rec(sides[i],psd[i])
    rec(box(),polys); return out
def face_uvs(m):
    md=m["meshData"]; t=next(s["data"] for s in md["faceVertexData"]["streams"] if s["semanticName"]=="texcoord" and s["semanticIndex"]==0); o=[]
    for e0 in md["faceEdgeIndices"]:
        u=[]; e=e0
        while True:
            u.append(t[md["edgeVertexDataIndices"][e]]); e=md["edgeNextIndices"][e]
            if e==e0: break
        o.append(np.array(u,float))
    return o
def axes(s,mat):
    """Hammer texture axes that reproduce the CS2 alignment for a texture of this size"""
    z=texsize(mat)
    if s.get("uv") is None or z is None or mat.startswith("TOOLS"): return None
    g,p0,t0=s["uv"]; o=[]
    for k in(0,1):
        L=np.linalg.norm(g[:,k])
        if L<1e-5 or L>1: return None
        U=g[:,k]/L; sc=1/(L*z[k]); o.append((U,(t0[k]*z[k]-(p0@U)/sc)%z[k],sc))
    if abs(np.dot(np.cross(o[0][0],o[1][0]),s["n"]))<.05: return None
    return o
# ---------- read ----------
els=load(SRC); world=next(e for e in els if e.type=="CMapWorld"); rep=collections.Counter(); notes=[]
W,D=[],[]; props=[]; ents=[]; srcvol=dstvol=0; PANES=[]
for n,ps in walk(world):
    k=cls(n)
    if n.type=="CMapMesh":
        if ps and cls(ps[-1])=="func_shatterglass": PANES.append((mesh(n)[0],ps[-1]["entity_properties"])); continue      # breakable glass: written below
        if any(cls(q).startswith("func_") for q in ps): continue
        v,fs=mesh(n); UV=face_uvs(n)
        if any("toolsskybox" in m for _,m in fs): rep["sky enclosure replaced"]+=1; SKY=(np.array(v).min(0),np.array(v).max(0)); continue
        if all("tools/toolstrigger" in m or "toolslightmapres" in m for _,m in fs): continue
        if all("/decal_" in m for _,m in fs): rep["dirt overlays left out (CS2 only so far)"]+=1; continue      # school_21_look.py: flat see-through faces; as brushes they would be solid 2-unit slabs
        fs=[(l,(m,UV[k])) for k,(l,m) in enumerate(fs)]
        for c in components(fs):
            kind,vol=classify(v,c); F=[]
            for l,m in c:
                q=normal(v,l); a=np.linalg.norm(q)
                if a>1e-3: F.append((q/a,(v[l]@(q/a)).mean(),tfmat(m[0]),uvfit(v[l],m[1]),v[l].mean(0)))
            if kind in("convex","flat"): P=[v[sorted({i for l,_ in c for i in l})]]
            elif kind=="concave":
                try: P=decompose(v,c)
                except RuntimeError: notes.append(f"mesh {n['nodeID']}: too complex, skipped"); rep["skipped"]+=1; continue
                got=sum(ConvexHull(p).volume for p in P if len(p)>3)
                if abs(got-vol)>max(.01*vol,16): notes.append(f"mesh {n['nodeID']}: split volume {got:.0f} vs {vol:.0f}")
                rep["concave split"]+=1
            else:                                                            # open sheet: give each face thickness
                P=[]
                for l,m in c:
                    q=normal(v,l); a=np.linalg.norm(q)
                    if a>1: P.append(np.concatenate([v[l],v[l]-q/a*2]))
                rep["sheet thickened"]+=1
            bad=0
            for p in P:
                b=hull(p,F)
                if b is None: bad+=1; continue
                b["id"]=n["nodeID"]; e=b["mx"]-b["mn"]
                axial=all(max(abs(s["n"]))>.9999 for s in b["sides"])
                big=axial and min(e)>=8 and sorted(e)[1]>=96 and sorted(e)[2]>=192
                (W if big else D).append(b); rep["brushes"]+=1
            if bad: notes.append(f"mesh {n['nodeID']}: {bad} sliver piece(s) dropped near {np.round(v.mean(0)).tolist()}")
    elif n.type=="CMapStaticOverlay": rep["overlays (decals) not converted"]+=1
    elif k.startswith("prop_"): props.append(n)
    elif k: ents.append(n)
# ---------- prop stand-ins ----------
BB=json.load(open("bounds.json")); S=[]; PL=collections.defaultdict(list); SKIP=re.compile(r"weed|grass/|clover|bush|shrub|fern|ivy|flower|davidii|barberry|huckleberry|glass|window|light|umbrella|food|book_|books|exit_sign|/plants?/")
SWAP=[]; SCALED={}; DEF=[(r"park_bench_3","models/shared/park_bench.mdl",6),(r"tree_large|mall_tree|maple_tree","models/props_foliage/tree_deciduous_01a.mdl",6),(r"tree","models/props_foliage/tree02.mdl",6),(r"barberry_02|huckleberry","models/props_foliage/shrub_03c.mdl",0),(r"davidii|barberry","models/props_foliage/shrub_03a.mdl",0)]
DOORS={}                                                                     # swinging doors (CS2) are fixed in TF2, in the state they start in
for n in props:
    p_=n["entity_properties"]
    if p_.get("classname")=="prop_door_rotating":
        turn=(-90. if p_.get("opendir")=="1" else 90.) if p_.get("tf2_state")=="open" else 0.; DOORS[p_.get("targetname")]=(np.array(n["origin"]),turn)
        if turn: a_=n["angles"]; n["angles"]=(a_[0],a_[1]+turn,a_[2])
        if p_["model"].endswith("door_leaf_hidden.vmdl"): rep["teal door leaves (the teal door model stands for them)"]+=1; continue
        rep["doors fixed "+("open" if turn else "shut")]+=1
def standin(m,a,b):
    """simple TF2 shape of a CS2 object TF2 has no model for: [(our texture, corner points)], in the object's own axes between a and b. [] = leave it out, None = not known"""
    box=lambda p,q:[(x,y,z) for x in(p[0],q[0]) for y in(p[1],q[1]) for z in(p[2],q[2])]; k=m.split("/")[-1][:-5]; w=b-a; c=(a+b)/2
    def bar(p,q,t=1.):                                                      # a rail from p to q, t = half its thickness (slopes allowed)
        p,q=np.array(p,float),np.array(q,float); return [tuple(e+np.array((x,y,z))) for e in(p,q) for x in(-t,t) for y in(-t,t) for z in(-t,t)]
    if re.search(r"music_kit|aztec_skybox|^hostage$",k): return []           # record sleeves on shelves, a toy-sized building, the CS2 hostage
    if k=="metal_railing_001_256": return []                                 # the ramp's own steel rails stand in the same place
    if k=="metal_railing_001_stairs_24": return [("galvanised",bar((x,0,x*2/3),(x,0,x*2/3+42))) for x in(0,24)]+[("galvanised",bar((0,0,z),(24,0,z+16))) for z in(22,42)]      # like our rail_stair_36, which it meets
    if k=="italy_railing_64_slp_a": return [("dark_metal",bar((0,0,z),(0,64,z-16))) for z in(41,9)]+[("dark_metal",bar((0,y,8-y/4),(0,y,41-y/4),.5)) for y in range(8,64,8)]+[("dark_metal",bar((0,0,0),(0,0,42)))]
    if k=="italy_railing_pole": return [("dark_metal",box(a,b))]
    if k.startswith("italy_gate"):
        u=max(1,round(w[1]/7)); return [("dark_metal",bar((0,a[1]+1,z),(0,b[1]-1,z))) for z in(8,b[2]-10)]+[("dark_metal",bar((0,a[1]+1+(w[1]-2)*i/u,1),(0,a[1]+1+(w[1]-2)*i/u,b[2]-1),1 if i in(0,u) else .6)) for i in range(u+1)]
    if "drop_crate" in k: return [("planks",box(a,b-[0,0,3])),("dark_metal",box(a+[-.5,-.5,w[2]-3],b+[.5,.5,0]))]
    if k=="it_mkt_table2": return [("planks",box((a[0],a[1],b[2]-3),b))]+[("timber_brown",box((x-2,y-2,0),(x+2,y+2,b[2]-3))) for x in(a[0]+4,b[0]-4) for y in(a[1]+4,b[1]-4)]
    if k.startswith("metal_crate"): return [("corrugated_grey",box(a,b))]
    if k.startswith("nuke_file_cabinet"): return [("laminate_white",box((a[0],max(a[1],-18),0),(b[0]-4,min(b[1],18),min(b[2],80))))]
    if k=="nuke_office_chair": return [("upholstery_green",box((-11,-11,17),(11,11,21))),("upholstery_green",box((-12,-9,23),(-9,9,44))),("plastic_dark",box((-1.5,-1.5,4),(1.5,1.5,17))),("plastic_dark",box((-11,-1.5,1),(11,1.5,4))),("plastic_dark",box((-1.5,-11,1),(1.5,11,4))),("plastic_dark",box((-12.5,-1.5,19),(-11,1.5,30)))]
    if k=="fire_extinguisher_case": return [("painted_red",box(a,b))]
    if k.startswith("baggage_luggage"): return [("plastic_dark",box(a,b))]
    return None
for n in props:
    m=n["entity_properties"]["model"]; o=np.array(n["origin"])
    if m.endswith("door_leaf_hidden.vmdl"): continue
    if "/glasswin/" in m:                                                   # clear CS2 window model (glass_windows.py): a pane of TF2 breakable glass of the same size
        w,h=(float(x) for x in re.search(r"glasswin_(\d+)x(\d+)",m).groups()); a_=math.radians(n["angles"][1]); Y=np.array([-math.sin(a_),math.cos(a_),0.])
        PANES.append((np.array([o-Y*w/2-[0,0,h/2],o+Y*w/2-[0,0,h/2],o+Y*w/2+[0,0,h/2],o-Y*w/2+[0,0,h/2]]),{"parentname":n["entity_properties"].get("parentname")})); rep["clear windows to TF2 glass"]+=1; continue
    if m.startswith("models/shared/"): d=dict(tf2=m[:-5]+".mdl",yaw=0,solid=6)
    else:
        if m not in PM: h=next((x for x in DEF if re.search(x[0],m)),None); PM[m]=dict(tf2=h[1],yaw=0,solid=h[2]) if h else dict(tf2="",yaw=0,solid=6)
        d=PM[m]
    if d["tf2"]:
        q=tfmodel(d["tf2"])
        if q is None or not q[2]: notes.append(f"prop map: {d['tf2']} {'not found' if q is None else 'cannot be a prop_static'} (for {m})")
        else:
            a=n["angles"]; sc=float(np.mean(n["scales"])); mdl=d["tf2"]
            tc=str(n["entity_properties"].get("rendercolor") or "255 255 255").split()[:3]
            if "cushion_floor" in mdl and tc!=["255"]*3: mdl=mdl.replace("cushion_floor","cushion_gold" if int(tc[2])<100 else "cushion_sky")       # the user coloured some cushions
            d=dict(d,tf2=mdl)
            if abs(sc-1)>.03 and mdl.startswith("models/shared/"): mdl=mdl[:-4]+"_x%03d.mdl"%round(sc*100); SCALED[mdl]=(d["tf2"],round(sc*100)/100)
            SWAP.append(dict(classname="prop_static",model=mdl,origin=n["origin"],angles="%g %g %g"%(round(a[0],3),round((a[1]+d["yaw"])%360,3),round(a[2],3)),solid=d["solid"],skin=0,disableshadows=0,fademindist=-1,fadescale=1)); rep["props swapped"]+=1; continue
    if 1: pass
    o=np.array(n["origin"]); PL[m].append([round(x,1) for x in n["origin"]]+[round(n["angles"][1])])
    if m not in BB or (SKIP.search(m) and "bookshelf" not in m) or n["entity_properties"]["classname"]=="prop_door_rotating": rep["props listed only"]+=1; continue
    a,b=(np.array(x)*np.array(n["scales"]) for x in BB[m]); tree="tree" in m
    if tree: a,b=np.array([-10,-10,a[2]]),np.array([10,10,b[2]])
    e=b-a
    if e[2]<20 or sorted(e)[1]<16 and sorted(e)[2]<40: rep["props listed only"]+=1; continue
    pad=np.maximum(0,2-e)/2; a,b=a-pad,b+pad
    q=np.array([[x,y,z] for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])])@rot(n["angles"]).T+o
    if "hedge" in m or tree:
        h=hull(q)
        if h: h["mat"]="NATURE/GRASS_01" if "hedge" in m else "WOOD/WOOD_BEAM01"; S.append(h); rep["prop stand-ins"]+=1
        continue
    k=standin(m,a,b)
    if k is None: raise SystemExit(f"no TF2 shape for {m}: add it to standin() (it used to become an orange test block, site notes 3 and 4)")
    if not k: rep["props left out of TF2 on purpose"]+=1
    for mat,pts in k:
        h=hull(np.array(pts,float)@rot(n["angles"]).T+o)
        if h: h["mat"]="shared/"+mat; S.append(h); rep["stand-in pieces"]+=1
# ---------- shell ----------
LOW=float(min(-8.,SKY[0][2])); mn=np.array([*SKY[0][:2],LOW]); mx=np.array([*SKY[1][:2],1536.]); print("sky shell",mn,mx); T=16; shell=[]
for ax in range(3):
    for s in(0,1):
        a,b=mn-T,mx+T
        if s: a[ax]=mx[ax]
        else: b[ax]=mn[ax]
        h=hull([[x,y,z] for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]); floor=ax==2 and not s
        h["mat"]="NATURE/DIRTGROUND001" if floor else "TOOLS/TOOLSSKYBOX"; shell.append(h)
if LOW<-8:      # the paddock across the street lies below the old floor (school_20_street.py): the floor goes down for it, and the rest of the map keeps its floor at -8 as a solid block
    h=hull([[x,y,z] for x in(mn[0],mx[0]) for y in(-7850.,mx[1]) for z in(LOW,-8.)]); h["mat"]="NATURE/DIRTGROUND001"; shell.append(h)
# ---------- surfaces nobody can see ----------
def hide():
    """faces pressed against another solid piece, or under the ground, are not drawn: saves TF2's limited corner points"""
    A=[b for b in W+D if b is not None]; clear=lambda b:any(s["mat"] and ("glass" in s["mat"].lower() or "chainlink" in s["mat"].lower()) for s in b["sides"])
    lo=np.array([b["mn"] for b in A]); hi=np.array([b["mx"] for b in A]); ok=np.array([not clear(b) for b in A]); H=[(np.array([s["n"] for s in b["sides"]]),np.array([s["d"] for s in b["sides"]])) for b in A]; cnt=0
    for i,b in enumerate(A):
        for s in b["sides"]:
            P=s["poly"]; c=P.mean(0); Q=np.vstack([c,c+(P-c)*.985,c+(P-c)*.5]); e=np.ptp(P,0)
            if e.max()>40:                                                      # grid over the whole face, so a gap in the middle is noticed
                u=P[1]-P[0]; u=u/np.linalg.norm(u); v_=np.cross(s["n"],u); a_,b_=(P-c)@u,(P-c)@v_; st=max(14,(np.ptp(a_)*np.ptp(b_)/700)**.5); g_=np.array([c+u*x+v_*y for x in np.arange(a_.min()+st/2,a_.max(),st) for y in np.arange(b_.min()+min(st,np.ptp(b_))/2,b_.max(),st)]); R_=np.roll(P,-1,0)-P
                if len(g_): g_=g_[[all(np.cross(R_[k],q-P[k])@s["n"]>0 for k in range(len(P))) for q in g_]]; Q=np.vstack([Q,g_]) if len(g_) else Q
            Q=Q+s["n"]*.35
            if s["n"][2]<-.9 and P[:,2].max()<-.5: s["hid"]=True; cnt+=1; continue
            near=np.where(ok&(lo<=Q.max(0)+.1).all(1)&(hi>=Q.min(0)-.1).all(1))[0]; left=np.ones(len(Q),bool)
            for j in near:
                if j==i: continue
                N,d=H[j]; left&=~((Q[left]@N.T<=d+.05).all(1)) if left.all() else ~np.array([(q@N.T<=d+.05).all() for q in Q])
                if not left.any(): s["hid"]=True; cnt+=1; break
    rep["hidden faces not drawn"]=cnt
hide()
# ---------- write ----------
nid=[10]; used=collections.Counter()
def I(): nid[0]+=1; return nid[0]
g=lambda x:("%.4f"%x).rstrip("0").rstrip(".").replace("-0","0") if abs(x)<5e-5 else ("%.4f"%x).rstrip("0").rstrip(".")
def solid(b,vg,col):
    o=['\tsolid\n\t{\n\t\t"id" "%d"\n'%I()]
    for s in b["sides"]:
        n=s["n"]; ax=int(np.argmax(abs(n))); mat="TOOLS/TOOLSNODRAW" if s.get("hid") else b.get("mat") or s["mat"] or "TOOLS/TOOLSNODRAW"; used[mat]+=1
        U,V=(("[0 1 0 0]","[0 0 -1 0]"),("[1 0 0 0]","[0 0 -1 0]"),("[1 0 0 0]","[0 -1 0 0]"))[ax]
        ax2=axes(s,mat); rep["faces with CS2 alignment" if ax2 else "faces with default alignment"]+=1
        U,V=("[%.5f %.5f %.5f %.3f] %.6f"%(*a,sh,sc) for a,sh,sc in ax2) if ax2 else (U+" 0.25",V+" 0.25")
        lm=128 if s["area"]>4e6 else 64 if s["area"]>4e5 else 32 if s["area"]>6e4 else 16
        o.append('\t\tside\n\t\t{\n\t\t\t"id" "%d"\n\t\t\t"plane" "%s"\n\t\t\t"material" "%s"\n\t\t\t"uaxis" "%s"\n\t\t\t"vaxis" "%s"\n\t\t\t"rotation" "0"\n\t\t\t"lightmapscale" "%d"\n\t\t\t"smoothing_groups" "0"\n\t\t}\n'%(I()," ".join("(%s)"%" ".join(g(x) for x in p) for p in s["p"]),mat,U,V,lm))
    o.append('\t\teditor\n\t\t{\n\t\t\t"color" "%s"\n\t\t\t"visgroupid" "%d"\n\t\t\t"visgroupshown" "1"\n\t\t\t"visgroupautoshown" "1"\n\t\t}\n\t}\n'%(col,vg)); return "".join(o)
def ent(vg,kv,body=""): return 'entity\n{\n\t"id" "%d"\n%s%s\teditor\n\t{\n\t\t"color" "220 30 220"\n\t\t"visgroupid" "%d"\n\t\t"visgroupshown" "1"\n\t\t"visgroupautoshown" "1"\n\t}\n}\n'%(I(),"".join('\t"%s" "%s"\n'%x for x in kv.items()),body,vg)
VG=[(1,"Structure"),(2,"Detail geometry"),(3,"CS2 prop stand-ins"),(4,"Lights"),(5,"Spawns and markers"),(6,"Sky shell"),(7,"Props")]
out=['versioninfo\n{\n\t"editorversion" "400"\n\t"mapversion" "1"\n\t"formatversion" "100"\n\t"prefab" "0"\n}\nvisgroups\n{\n'+"".join('\tvisgroup\n\t{\n\t\t"name" "%s"\n\t\t"visgroupid" "%d"\n\t\t"color" "120 180 90"\n\t}\n'%(b,a) for a,b in VG)+'}\nworld\n{\n\t"id" "1"\n\t"mapversion" "1"\n\t"classname" "worldspawn"\n\t"skyname" "sky_tf2_04"\n\t"maxpropscreenwidth" "-1"\n']
import look; from paths import TF_CUSTOM
if look.LOOK and os.path.exists(f"{TF_CUSTOM}/materials/skybox/school_skyup.vtf"): out[0]=out[0].replace("sky_tf2_04","school_sky")       # the photographed sky, as in CS2 (build_textures.py writes it, build.py packs it)
out+=[solid(b,6,"90 90 200") for b in shell]+[solid(b,1,"0 180 220") for b in W]; out.append("}\n")
# ---------- pieces scaled in Hammer: TF2 cannot scale a static prop, so compile a copy at that size ----------
def rescale(new,old,s):
    from paths import BUILD,TF_CUSTOM,STUDIOMDL; import shutil,subprocess,glob; a,b=(os.path.basename(x)[:-4] for x in(old,new)); dst=f"{TF_CUSTOM}/models/shared"; src=f"{TF}tf/models/shared"; q=f"{BUILD}/{a}/{a}.qc"
    if os.path.exists(f"{dst}/{b}.mdl") and os.path.getmtime(f"{dst}/{b}.mdl")>os.path.getmtime(f"{BUILD}/{a}/{a}.smd") and os.path.exists(f"{BUILD}/{b}/{b}.json") and os.path.exists(f"{dst}/{b}.phy")==os.path.exists(f"{dst}/{a}.phy"): return
    t=open(q).read().replace(f'"shared/{a}.mdl"',f'"shared/{b}.mdl"').replace("$scale 1\n",f"$scale {s:g}\n"); open(f"{BUILD}/{a}/{b}.qc","w",newline="\n").write(t); subprocess.run([STUDIOMDL,"-nop4","-game",f"{TF}tf",f"{BUILD}/{a}/{b}.qc".replace("/","\\")],capture_output=True,cwd=os.path.dirname(STUDIOMDL)); got=glob.glob(f"{src}/{b}.*")
    for f in got: shutil.move(f,f"{dst}/{os.path.basename(f)}")
    if got: os.makedirs(f"{BUILD}/{b}",exist_ok=True); shutil.copy(f"{BUILD}/{a}/{a}.json",f"{BUILD}/{b}/{b}.json")
    else: notes.append(f"{b}: scaled copy failed")
for new,(old,s) in SCALED.items(): rescale(new,old,s)
rep["sizes made for scaled props"]=len(SCALED)
# ---------- small pieces become models ----------
# Rails, posts, trims, window panes and painted lines: as world detail each one forces extra joins and cuts the map into more leaves, and as brush entities they add
# leaves of their own. Baked into models they cost none of TF2's limited corner points, joins or ambient samples. One model per 1024-unit square and up to 60 pieces.
import glob, subprocess; from paths import BUILD, TF_CUSTOM, STUDIOMDL
thin=lambda b:len(b["sides"])==6 and min(s["area"] for s in b["sides"])<230
def shared(b): return all(s.get("hid") or (s["mat"] or "").lower().startswith("shared/") and s.get("uv") is not None for s in b["sides"])
cells=collections.defaultdict(list); rest=collections.defaultdict(list)
for b in D:
    if thin(b): q=(b["mn"]+b["mx"])/2//1024; gl=any("glass_" in (s["mat"] or "").lower() for s in b["sides"]); (cells if shared(b) else rest)[(int(q[0]),int(q[1]),gl)].append(b)
D=[b for b in D if not thin(b)]; sname=os.path.basename(SRC)[:-5]; HS=[(np.array([s["n"] for s in b["sides"]]),np.array([s["d"] for s in b["sides"]])) for b in W+D]
def clearpoint(v):
    """somewhere open close to the pieces, to take the model's light from"""
    c=np.mean([(b["mn"]+b["mx"])/2 for b in v],0); C=[(b["mn"]+b["mx"])/2+d for b in v for d in np.array([(14,0,0),(-14,0,0),(0,14,0),(0,-14,0),(0,0,14)],float)]; C.sort(key=lambda q:np.linalg.norm(q-c))
    for q in C:
        if not any((N@q<=d+2).all() for N,d in HS): return q
    return C[0]
import phy; LUMPS=[]
def solidshape(b,i):
    """-> function moving a corner of the piece to its place in the collision mesh. Sheets get at least 1 unit of thickness (studiomdl replaces thinner ones by a lump around
       the whole model) and every piece shrinks by its own hair's breadth, so that pieces that share a corner are not welded together"""
    P=np.vstack([s["poly"] for s in b["sides"]]); mid=(P.min(0)+P.max(0))/2; e,n=min(((np.ptp(P@s["n"]),s["n"]) for s in b["sides"]),key=lambda x:x[0]); h=(P@n).min()/2+(P@n).max()/2; r=1-np.minimum(.04+.01*(i%12),.2*np.ptp(P,0))/np.maximum(np.ptp(P,0),1)
    def f(q):
        q=q+n*((q@n-h)*(1/e-1)) if e<1 else q
        return mid+(q-mid)*r
    return f,mid
def bary(n):
    """weights of the corners of the n*n small triangles that fill a triangle: TF2 lights models only at their corners, so big faces need corners inside them"""
    g=lambda i,j:(1-(i+j)/n,i/n,j/n); T=[]
    for i in range(n):
        for j in range(n-i):
            T.append((g(i,j),g(i+1,j),g(i,j+1)))
            if i+j<n-1: T.append((g(i+1,j),g(i+1,j+1),g(i,j+1)))
    return T
def split3(A,B,C,T=72):
    n=min(6,int(np.ceil(max(np.linalg.norm(B-A),np.linalg.norm(C-B),np.linalg.norm(A-C))/T)))
    return [(A,B,C)] if n<=1 else [tuple(A*w[0]+B*w[1]+C*w[2] for w in t) for t in bary(n)]
def bake(k,v,glass):
    n=f"map_{sname}_{k:03d}"; o=f"{BUILD}/{n}"; os.makedirs(o,exist_ok=True); c=np.round(np.mean([(b["mn"]+b["mx"])/2 for b in v],0)); head='version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\ntriangles\n'; R,P,mt=[head],[head],set(); hulls=0
    for b in v:
        col=b["mx"][2]>3; hulls+=col; shp,mid=solidshape(b,hulls)
        for s in b["sides"]:
            Q=s["poly"]; hid=s.get("hid"); L=[]
            if not hid: g_,p0,t0=s["uv"]; m=s["mat"].split("/")[-1].lower(); mt.add(m)
            for a in range(1,len(Q)-1):
                for buf,name in((R,None if hid else m),(P,"phys" if col else None)):
                    if name is None: continue
                    for T3 in([(Q[0],Q[a],Q[a+1])] if name=="phys" else split3(Q[0],Q[a],Q[a+1])):
                        buf.append(name+"\n")
                        for q in T3:
                            uv=(0,0) if name=="phys" else (t0[0]+(q-p0)@g_[:,0],1-(t0[1]+(q-p0)@g_[:,1])); nn=(q-mid)/np.linalg.norm(q-mid) if name=="phys" else s["n"]      # smooth corners: with flat ones studiomdl cannot tell the pieces apart and wraps them all in one big invisible lump
                            buf.append("0 %.4f %.4f %.4f %.5f %.5f %.5f %.5f %.5f\n"%(*((shp(q) if name=="phys" else q)-c),*nn,*uv))
    open(f"{o}/{n}.smd","w",newline="\n").write("".join(R)+"end\n"); lit=clearpoint(v)-c
    q=f'$modelname "shared/{n}.mdl"\n$staticprop\n$scale 1\n$origin 0 0 0 -90\n$surfaceprop "{"glass" if glass else "metal"}"\n$cdmaterials "models/shared/"\n$illumposition {lit[0]:.1f} {lit[1]:.1f} {lit[2]:.1f}\n$body body "{n}.smd"\n$sequence idle "{n}.smd" fps 1\n'
    if hulls: open(f"{o}/{n}_phys.smd","w",newline="\n").write("".join(P)+"end\n"); q+=f'$collisionmodel "{n}_phys.smd" {{\n\t$concave\n\t$maxconvexpieces 128\n\t$mass 100\n}}\n'
    open(f"{o}/{n}.qc","w",newline="\n").write(q); json.dump(dict(materials=sorted(mt)),open(f"{o}/{n}.json","w")); r=subprocess.run([STUDIOMDL,"-nop4","-game",TFDIR,f"{o}/{n}.qc".replace("/","\\")],capture_output=True,text=True,errors="replace",cwd=os.path.dirname(STUDIOMDL)); dst=f"{TF_CUSTOM}/models/shared"; got=glob.glob(f"{TFDIR}/models/shared/{n}.*")
    for f in got: shutil.move(f,f"{dst}/{os.path.basename(f)}")
    if not any(f.endswith(".mdl") for f in got): notes.append(f"{n}: MODEL FAILED "+(r.stdout+r.stderr)[-300:])
    if hulls and not os.path.exists(f"{dst}/{n}.phy"): notes.append(f"{n}: no collision made")
    elif hulls:
        A=phy.phy(f"{dst}/{n}.phy"); want=sum(float(np.prod(np.maximum(np.ptp(np.vstack([s["poly"] for s in x["sides"]]),0),1))) for x in v if x["mx"][2]>3)
        if len(A)!=hulls or phy.box(A)>want*1.3+500: LUMPS.append(f"{n}: {len(A)} collision pieces instead of {hulls}, volume {phy.box(A):.0f} instead of {want:.0f}")
    return ent(7,{"classname":"prop_static","model":f"models/shared/{n}.mdl","origin":" ".join("%d"%x for x in c),"angles":"0 0 0","solid":"6" if hulls else "0","skin":"0","disableshadows":"1" if glass else "0","fademindist":"-1","fadescale":"1"})
import shutil; from concurrent.futures import ThreadPoolExecutor; TFDIR=BUILD.split("/build")[0]; from paths import TF as _tf; TFDIR=f"{_tf}/tf"
for f in glob.glob(f"{TF_CUSTOM}/models/shared/map_{sname}_*"): os.remove(f)
jobs=[(v[i:i+60],k[2]) for k,v in sorted(cells.items()) for i in range(0,len(v),60)]
with ThreadPoolExecutor(8) as ex: MODELS=list(ex.map(lambda a:bake(a[0],*a[1]),enumerate(jobs)))
if os.path.isdir(f"{TFDIR}/models/shared") and not os.listdir(f"{TFDIR}/models/shared"): os.rmdir(f"{TFDIR}/models/shared")
if LUMPS: print("COLLISION WRONG in",len(LUMPS),"baked models:",*LUMPS[:12],sep="\n  "); sys.exit(1)
out+=MODELS; rep["small pieces baked into models"]=sum(len(v) for v,_ in jobs); rep["baked models"]=len(jobs)
groups=[v[i:i+90] for _,v in sorted(rest.items()) for i in range(0,len(v),90)]; rep["thin brushes grouped"]=sum(map(len,groups)); rep["brush entities"]=len(groups)
out+=[ent(2,{"classname":"func_brush","origin":vec0,"Solidity":"0","StartDisabled":"0","solidbsp":"0","vrad_brush_cast_shadows":"1","disableshadows":"1","spawnflags":"2"},"".join(solid(b,2,"0 200 100") for b in v)) for v in groups for vec0 in [" ".join("%d"%x for x in np.mean([s["p"][1] for b in v for s in b["sides"]],0))]]
out+=[ent(2,{"classname":"func_detail"},solid(b,2,"0 200 100")) for b in D]+[ent(3,{"classname":"func_detail"},solid(b,3,"230 150 40")) for b in S]
vec=lambda p:" ".join(g(float(x)) for x in p); sites=0
# ---------- breakable glass: every CS2 shatter pane becomes a thin breakable glass brush (tf2_glass_sides.py later makes the ones into shut rooms plain glass) ----------
for P,pp in PANES:
    P=np.array(P,float); d=DOORS.get(pp.get("parentname"))
    if d is not None and d[1]:                                                 # glass in a door that starts open turns with it
        c,s_=math.cos(math.radians(d[1])),math.sin(math.radians(d[1])); q=P-d[0]; P=np.c_[d[0][0]+q[:,0]*c-q[:,1]*s_,d[0][1]+q[:,0]*s_+q[:,1]*c,P[:,2]]
    nrm=np.cross(P[1]-P[0],P[2]-P[0]); nrm/=np.linalg.norm(nrm); b=hull(np.vstack([P+nrm*.5,P-nrm*.5]))
    if b is None: rep["glass panes too small for TF2"]+=1; continue
    for s in b["sides"]: s["mat"]="shared/glass_clear" if abs(np.dot(s["n"],nrm))>.9 else "TOOLS/TOOLSNODRAW"; s["uv"]=None
    out.append(ent(2,{"classname":"func_breakable","origin":vec(P.mean(0)),"material":"0","health":"5","propdata":"0","spawnflags":"0","minhealthdmg":"0","explodemagnitude":"0","nodamageforces":"0","PerformanceMode":"0","disableshadows":"1","school_glass":"1"},solid(b,2,"120 200 255"))); rep["breakable glass panes"]+=1
PLANT=re.compile(r"/(tree_|bush_|shrub_|hedge_|plant_|planter_tree|groundcover_)")
for x in SWAP:
    if PLANT.search(x["model"]) or re.search(r"/(shade_sail|umbrella_|flag_)",x["model"]): x["disablevertexlighting"]="1"     # light baked per corner makes leaf cards blotchy
    if x["solid"]==6 and x["model"].startswith("models/shared/") and not os.path.exists(f"{TF_CUSTOM}/{x['model'][:-4]}.phy"): x["solid"]=0; rep["props without a collision shape set to not solid"]+=1
    x["origin"]=vec(x["origin"]); out.append(ent(7,x))
for n in ents:
    k=cls(n); o=np.array(n["origin"]); y=round(n["angles"][1])%360
    if k in("info_player_counterterrorist","info_player_terrorist"):
        red=k.endswith("counterterrorist"); rep["RED spawns" if red else "BLU spawns"]+=1
        out.append(ent(5,{"classname":"info_player_teamspawn","origin":vec(o+[0,0,2]),"angles":"0 %d 0"%y,"TeamNum":"2" if red else "3","StartDisabled":"0"}))
    elif k=="light_rect":
        f=rot(n["angles"])[:,0]; rep["lights"]+=1
        out.append(ent(4,{"classname":"light","origin":vec(o+f*10),"_light":"255 244 225 90","_quadratic_attn":"1"}))
    elif k=="func_bomb_target":
        s="AB"[int(n["entity_properties"]["bomb_site_designation"])]; c=[mesh(m)[0] for m,_ in walk(n) if m.type=="CMapMesh"][0]; sites+=1
        out.append(ent(5,{"classname":"info_target","targetname":"bombsite_"+s,"origin":vec((c.min(0)+c.max(0))/2+[0,0,40])}))
out.append(ent(4,{"classname":"light_environment","origin":"970 -389 600","angles":"0 45 0","pitch":"-45","_light":"255 240 210 400","_ambient":"170 190 220 150","_lightHDR":"-1 -1 -1 1","_ambientHDR":"-1 -1 -1 1","SunSpreadAngle":"3"}))
# fixed exposure and little bloom, as TF2's own maps set: without it white walls in the sun blow out
out.append(ent(4,{"classname":"env_tonemap_controller","targetname":"school_tonemap","origin":"970 -389 640"}))
out.append(ent(4,{"classname":"logic_auto","origin":"970 -389 680","spawnflags":"1"},'\tconnections\n\t{\n'+"".join('\t\t"OnMapSpawn" "school_tonemap,%s,%s,0,-1"\n'%x for x in(("SetAutoExposureMin","0.8"),("SetAutoExposureMax","1.1"),("SetBloomScale","0.3")))+'\t}\n'))
out.append('cameras\n{\n\t"activecamera" "-1"\n}\n'); open(OUT,"w",newline="\r\n").write("".join(out))
json.dump({k:v for k,v in sorted(PL.items(),key=lambda t:-len(t[1]))},open(OUT[:-4]+"_props.json","w"),indent=0)
for p,d in((MMP,MM),(PMP,PM)): json.dump(dict(sorted(d.items())),open(p,"w"),indent=1)
from srctools.vpk import VPK
have=set()
for p in("tf/tf2_misc_dir.vpk","hl2/hl2_misc_dir.vpk"): have|={f.filename.lower() for f in VPK(TF+p)}
print(dict(rep)); print("structural",len(W),"detail",len(D),"stand-ins",len(S)); print("sides mixing several CS2 materials (one kept):",conflicts); print("\n".join(sorted(set(notes)))); print(used.most_common()); print("MISSING MATERIALS",[m for m in used if texsize(m) is None])
