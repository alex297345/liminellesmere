"""Do any trees, hedges or bushes poke into a roof or wall?   python check_plants.py [map name]
   Reads the plants' shapes from shared/props through Blender and tests every leaf corner against the map's solid pieces."""
import sys, os, re, math, subprocess, tempfile, numpy as np; from scipy.spatial import ConvexHull; from vmapedit import *; from paths import *
name=sys.argv[1] if len(sys.argv)>1 else "the_school"; M=Map(f"{CS_CONTENT}/maps/{name}.vmap"); T=tempfile.mkdtemp().replace("\\","/")
R=re.compile(r"models/shared/((?:tree|plant|hedge|bush|shrub|groundcover|planter)_\w+)\.vmdl"); P=[(i,R.match(e["entity_properties"].get("model","")),e) for i,e in M.ids.items() if e.type=="CMapEntity"]; P=[(i,m[1],e) for i,m,e in P if m]
code=f"""import bpy,numpy as np
for n in {sorted({n for _,n,_ in P})!r}:
    with bpy.data.libraries.load("{ROOT}/shared/props/"+n+".blend") as (a,b): b.objects=[o for o in a.objects if not o.lower().startswith("col")]
    np.save("{T}/"+n+".npy",np.array([tuple(o.matrix_world@v.co) for o in b.objects if o and o.type=="MESH" for v in o.data.vertices]))
"""
open(T+"/x.py","w").write(code); subprocess.run([BLENDER,"-b","-P",T+"/x.py"],capture_output=True)
H=[]
for i,e in M.ids.items():
    if e.type!="CMapMesh" or any("tool" in m for m in e["meshData"]["materials"]): continue
    v=M.verts(e); a,b=v.min(0),v.max(0)
    if b[2]<40 or (b-a).max()>9000: continue                                   # ground, beds, kerbs
    try: h=ConvexHull(v); H.append((i,a,b,h.equations,e["meshData"]["materials"][0].split("/")[-1][:-5]))
    except Exception: pass
bad=0
for i,n,e in P:
    v=np.load(f"{T}/{n}.npy"); y=math.radians(e["angles"][1]); v=v@np.array([[math.cos(y),math.sin(y),0],[-math.sin(y),math.cos(y),0],[0,0,1]])+e["origin"]; lo,hi=v.min(0),v.max(0)
    for j,a,b,q,m in H:
        if (hi<a).any() or (lo>b).any(): continue
        k=int(((v@q[:,:3].T+q[:,3]).max(1)<-1.5).sum())
        if k>6: bad+=1; print(f"{n} at {[round(x) for x in e['origin']]} has {k} of {len(v)} corners inside piece {j} ({m}) {a.round().astype(int).tolist()} {b.round().astype(int).tolist()}")
print("plants checked",len(P),"| overlaps",bad)
