"""python wing.py x0 x1 y0 y1   big meshes and wall props of one block, compactly"""
import sys; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools"); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); a,b,c,d=map(float,sys.argv[1:5]); P={}
for i,e in sorted(M.ids.items()):
    if e.type=="CMapMesh":
        v=M.verts(e); lo,hi=v.min(0),v.max(0)
        if lo[0]<a-60 or hi[0]>b+60 or lo[1]<c-60 or hi[1]>d+60 or (hi-lo).max()<60 or hi[2]<20: continue
        print(i,lo.round().astype(int).tolist(),hi.round().astype(int).tolist(),len(v),[m.split("/")[-1][:-5] for m in e["meshData"]["materials"]][-2:])
    elif e.type=="CMapEntity" and "origin" in e.a:
        o=e["origin"]; m=str(e["entity_properties"].get("model","")).split("/")[-1][:-5]
        if a-40<=o[0]<=b+40 and c-40<=o[1]<=d+40 and m.startswith(("wall_","open_","door","glazed")): P.setdefault((m,round(e["angles"][1])),[]).append((round(o[0]),round(o[1]),round(o[2])))
        elif a-40<=o[0]<=b+40 and c-40<=o[1]<=d+40 and m: P.setdefault(("other",0),[]).append(m)
from collections import Counter
for k,v in sorted(P.items()): print(k,v if k[0]!="other" else dict(Counter(v)))
