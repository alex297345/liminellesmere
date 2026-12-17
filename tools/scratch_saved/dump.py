import sys; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools")
from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); a,b,c,d=map(float,sys.argv[1:5])
for i,e in sorted(M.ids.items()):
    if e.type=="CMapMesh":
        v=M.verts(e); lo,hi=v.min(0),v.max(0)
        if hi[0]<a or lo[0]>b or hi[1]<c or lo[1]>d or (hi-lo)[:2].max()>9000: continue
        print(i,"P%s"%M.par[i]["nodeID"] if M.par[i] is not M.w else "",lo.round().astype(int).tolist(),hi.round().astype(int).tolist(),len(v),[m.split("/")[-1][:-5] for m in e["meshData"]["materials"]])
    elif e.type=="CMapEntity" and "origin" in e.a:
        o=e["origin"]
        if a<=o[0]<=b and c<=o[1]<=d: p=e["entity_properties"]; print(i,p.get("classname"),[round(q) for q in o],round(e["angles"][1]),p.get("model","").split("/")[-1])
