"""python near.py x0 x1 y0 y1 [zmax] : props and mesh boxes of the_school.vmap inside a rectangle"""
import sys; sys.path.insert(0,"."); from vmapedit import *; from paths import *; import numpy as np
x0,x1,y0,y1=map(float,sys.argv[1:5]); M=Map(f"{CS_CONTENT}/maps/the_school.vmap")
for i,e in M.ids.items():
    if e.type=="CMapEntity":
        o=e["origin"]; p=e["entity_properties"]
        if x0<=o[0]<=x1 and y0<=o[1]<=y1 and p.get("model"): print("P",i,str(p["model"]).split("/")[-1][:-5],[round(v) for v in o],round(e["angles"][1]),p.get("classname"),p.get("targetname") or "")
    elif e.type=="CMapMesh":
        v=M.verts(e); lo,hi=v.min(0),v.max(0); c=(lo+hi)/2
        if x0<=c[0]<=x1 and y0<=c[1]<=y1: print("M",i,[round(a) for a in lo],[round(a) for a in hi],",".join(sorted({m.split("/")[-1][:-5] for m in e["meshData"]["materials"]})),M.par[i].type if M.par[i].type=="CMapEntity" else "")
