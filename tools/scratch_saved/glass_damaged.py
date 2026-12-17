"""THROWAWAY: six options for broken glass on the six lowest panes of B block's west wing outer wall (x -541). Edits the_school.vmap in place; school_build.py restores it."""
import sys; sys.path.insert(0,"."); from vmapedit import *; from paths import *; import numpy as np, json
OPT=["materials/shared/glass_clear.vmat","materials/de_inferno/glass/inferno_glass_01.vmat","materials/glass/glass_plate_shatter.vmat","materials/shared/glass_shatter_clear.vmat",
     "workshop/content_examples/breakable_glass/breakable_glass_01_broken.vmat",""]              # DamagedMaterial per pane; the panes keep glass_generic_shatter
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); P=[]
for e in M.ids.values():
    if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="func_shatterglass":
        v=M.verts(e["children"][0]); c=v.mean(0)
        if abs(c[0]+541)<5 and abs(c[2]-108)<6: P.append((c[1],e,v))
P.sort(key=lambda x:x[0]); out=[]
for (y,e,v),m in zip(P,OPT):
    m and e["entity_properties"].add("DamagedMaterial",5,m); out.append(dict(y=float(y),y0=float(v[:,1].min()),y1=float(v[:,1].max()),mat=m))
M.save(f"{CS_CONTENT}/maps/the_school.vmap"); json.dump(out,open(sys.argv[1],"w"),indent=1); print(*[(round(o["y"]),o["mat"].split("/")[-1]) for o in out],sep="\n")
