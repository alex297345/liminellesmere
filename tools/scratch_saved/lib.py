import sys; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools")
from vmapedit import *; from paths import *; from collections import Counter
A=Map(f"{CS_CONTENT}/maps/the.vmap"); B=Map(f"{CS_CONTENT}/maps/the_school.vmap"); x0,x1,y0,y1=map(float,sys.argv[1:5])
def inside(M,e):
    if e.type=="CMapMesh": v=M.verts(e); a,b=v.min(0),v.max(0); return a[0]>=x0 and b[0]<=x1 and a[1]>=y0 and b[1]<=y1
    return "origin" in e.a and x0<=e["origin"][0]<=x1 and y0<=e["origin"][1]<=y1
short=lambda m:m.split("/")[-1].replace(".vmat","").replace(".vmdl","")
print("-- original meshes"); mt=Counter()
for i,e in sorted(A.ids.items()):
    if e.type=="CMapMesh" and inside(A,e):
        v=A.verts(e); a,b=v.min(0).round().astype(int).tolist(),v.max(0).round().astype(int).tolist(); ms=[short(m) for m in e["meshData"]["materials"]]; mt.update(ms); now=[short(m) for m in B.ids[i]["meshData"]["materials"]] if i in B.ids else "REMOVED"
        if now!=ms or "-v" in sys.argv: print(i,a,b,ms,"->",now)
print("materials",mt.most_common()); P=Counter(); G=Counter(); O=Counter()
for i,e in A.ids.items():
    if e.type=="CMapEntity" and inside(A,e): m=short(str(e["entity_properties"].get("model",""))) or e["entity_properties"].get("classname"); P[m]+=1; G[m]+=i not in B.ids
    if e.type=="CMapStaticOverlay" and inside(A,e): O[1]+=1
print("props",P.most_common()); print("props removed",{k:v for k,v in G.items() if v}); print("overlays",O)
