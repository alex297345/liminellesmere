import sys; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools")
from vmapedit import *; from paths import *
A=Map(f"{CS_CONTENT}/maps/the.vmap"); M=Map(f"{CS_CONTENT}/maps/the_school.vmap")
n=0
for i,e in M.ids.items():
    if i not in A.ids and e.type=="CMapMesh" and any("shared" not in m for m in e["meshData"]["materials"]): n+=1; v=M.verts(e); print(i,v.min(0).round(),v.max(0).round())
print("strays",n,"total new",len(set(M.ids)-set(A.ids)))
