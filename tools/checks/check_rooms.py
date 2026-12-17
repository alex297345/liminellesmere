"""the rooms between the classrooms of A and B blocks exist: walls across both wings at y -46 and 289 (B) and the same 4544 further (A)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); B=[(M.verts(e).min(0),M.verts(e).max(0)) for e in M.ids.values() if e.type=="CMapMesh"]
miss=[]
for dy in(0,-4544):
    for y in(-46,289):
        for x0,x1 in((-538,-38),(870,1370)):
            if not any(lo[1]<y+dy+1 and hi[1]>y+dy-1 and hi[1]-lo[1]<12 and lo[0]<x1 and hi[0]>x0 and hi[0]-lo[0]>100 and hi[2]>150 for lo,hi in B): miss.append((x0,y+dy))
assert not miss, f"walls between classrooms missing at {miss}"
print("OK")

# reception's inside exists (a comment once swallowed the reception(M,r) call): its sign, the infirmary sign, and the covered walk north of the far door
P_=[str(e["entity_properties"].get("model","")) for e in M.ids.values() if e.type=="CMapEntity"]
assert any("sign_reception" in m for m in P_) and any("sign_infirmary" in m for m in P_), "reception's inside is missing"
print("OK reception")
