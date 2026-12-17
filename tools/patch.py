s=open("vmap2vmf.py").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep("from scipy.spatial import ConvexHull\n","from scipy.spatial import ConvexHull\nfrom tfcontent import texsize, model as tfmodel\nfrom paths import ROOT\n")
rep('def tfmat(m): return next(t for r,t in MATS if re.search(r,m))','''MMP,PMP=ROOT+"/shared/material_map.json",ROOT+"/shared/prop_map.json"
jl=lambda p:json.load(open(p)) if os.path.exists(p) else {}
MM,PM=jl(MMP),jl(PMP); conflicts=0
def tfmat(m):
    """materials/shared/x.vmat maps itself; everything else goes through shared/material_map.json (edit it freely)"""
    if m.startswith("materials/shared/"): return "shared/"+m[17:-5]
    if m not in MM: MM[m]=next(t for r,t in MATS if re.search(r,m))
    return MM[m]
def uvfit(p,t):
    """world position -> texture coordinate, exactly as stored in the .vmap"""
    g=np.linalg.lstsq(p-p.mean(0),t-t.mean(0),rcond=1e-6)[0]; return g,p.mean(0),t.mean(0)''')
rep("import sys, json, glob, re","import sys, json, glob, re, os")
rep('''(r"siding","WOOD/WOOD_WALL002")''','''(r"siding","shared/siding")'''); rep('''(r"wood|plank","WOOD/WOOD_FLOOR001")''','''(r"wood_planks_clean","shared/planks"),(r"wood|plank","WOOD/WOOD_FLOOR001")''')
# carry uv with each source face
rep('mat=max(((np.dot(n,f[0])-min(abs(f[1]-d),50)/100,f[2]) for f in faces),default=(0,None))','''near=sorted(faces,key=lambda f:-(np.dot(n,f[0])*4-min(abs(f[1]-d),50)/10-min(np.linalg.norm(f[4]-c),5000)/1e5)); f0=near[0] if near and np.dot(n,near[0][0])>.7 else None
        if f0 is not None:
            global conflicts; conflicts+=len({f[2] for f in faces if np.dot(n,f[0])>.999 and abs(f[1]-d)<.1 and np.ptp(pts@np.eye(3),0).max()>0})>1''')
rep('mat=mat[1] if mat[0]>.7 else None))','mat=f0[2] if f0 is not None else None,uv=f0[3] if f0 is not None else None))')
# faces get (normal, offset, material, uvfit, centre)
rep('v,fs=mesh(n)\n        if any("toolsskybox"','v,fs=mesh(n); UV=face_uvs(n)\n        if any("toolsskybox"')
rep('for c in components(fs):\n            kind','fs=[(l,(m,UV[k])) for k,(l,m) in enumerate(fs)]\n        for c in components(fs):\n            kind')
rep('if a>1e-3: F.append((q/a,(v[l]@(q/a)).mean(),tfmat(m)))','if a>1e-3: F.append((q/a,(v[l]@(q/a)).mean(),tfmat(m[0]),uvfit(v[l],m[1]),v[l].mean(0)))')
rep('''# ---------- read ----------''','''def face_uvs(m):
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
# ---------- read ----------''')
rep('''"uaxis" "%s 0.25"\\n\\t\\t\\t"vaxis" "%s 0.25"''','''"uaxis" "%s"\\n\\t\\t\\t"vaxis" "%s"'''); 
rep('''        lm=128 if''','''        ax2=axes(s,mat); rep["faces with CS2 alignment" if ax2 else "faces with default alignment"]+=1
        U,V=("[%.5f %.5f %.5f %.3f] %.6f"%(*a,sh,sc) for a,sh,sc in ax2) if ax2 else (U+" 0.25",V+" 0.25")
        lm=128 if''')
# props: swap list
rep('''for n in props:
    m=n["entity_properties"]["model"]; o=np.array(n["origin"]);''','''SWAP=[]; DEF=[(r"park_bench_3","models/shared/park_bench.mdl",6),(r"tree_large|mall_tree|maple_tree","models/props_foliage/tree_deciduous_01a.mdl",6),(r"tree","models/props_foliage/tree02.mdl",6),(r"barberry_02|huckleberry","models/props_foliage/shrub_03c.mdl",0),(r"davidii|barberry","models/props_foliage/shrub_03a.mdl",0)]
for n in props:
    m=n["entity_properties"]["model"]; o=np.array(n["origin"])
    if m.startswith("models/shared/"): d=dict(tf2=m[:-5]+".mdl",yaw=0,solid=6)
    else:
        if m not in PM: h=next((x for x in DEF if re.search(x[0],m)),None); PM[m]=dict(tf2=h[1],yaw=0,solid=h[2]) if h else dict(tf2="",yaw=0,solid=6)
        d=PM[m]
    if d["tf2"]:
        q=tfmodel(d["tf2"])
        if q is None or not q[2]: notes.append(f"prop map: {d['tf2']} {'not found' if q is None else 'cannot be a prop_static'} (for {m})")
        else:
            a=n["angles"]; SWAP.append(dict(classname="prop_static",model=d["tf2"],origin=n["origin"],angles="%g %g %g"%(round(a[0],3),round((a[1]+d["yaw"])%360,3),round(a[2],3)),solid=d["solid"],skin=0,disableshadows=0,fademindist=-1,fadescale=1)); rep["props swapped"]+=1; continue
    if 1: pass
    o=np.array(n["origin"]);''')
rep('for n in ents:\n','''for x in SWAP: x["origin"]=vec(x["origin"]); out.append(ent(7,x))
for n in ents:\n'''); rep('(6,"Sky shell")]','(6,"Sky shell"),(7,"Props")]')
rep('from srctools.vpk import VPK\nhave=set()','for p,d in((MMP,MM),(PMP,PM)): json.dump(dict(sorted(d.items())),open(p,"w"),indent=1)\nfrom srctools.vpk import VPK\nhave=set()')
rep('if "materials/%s.vmt"%m.lower() not in have]','if texsize(m) is None]'); rep('print("\\n".join(notes))','print("sides mixing several CS2 materials (one kept):",conflicts); print("\\n".join(sorted(set(notes))))')
open("vmap2vmf.py","w").write(s)
