"""every swinging door leaf can turn its full 90 degrees without passing through a wall piece or a solid prop (sampled every 5 degrees)"""
import sys,os,math,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); E=[e for e in M.ids.values() if e.type=="CMapEntity"]
D=[e for e in E if e["entity_properties"].get("classname")=="prop_door_rotating" and "/shared/door_leaf_" in e["entity_properties"]["model"]]
W={"door_leaf_single":56,"door_leaf_low":56,"door_leaf_hidden":56,"door_leaf_wide":60,"door_leaf_room_doors":47,"door_leaf_hall_doors_wide":48.5,"door_leaf_hall_doors_narrow":42,"door_leaf_library_doors":47}
B=[]                                                     # obstacles: boxes of wall-like meshes and of solid props
for i,e in M.ids.items():
    if e.type=="CMapMesh" and not (M.par[i].type=="CMapEntity" and M.par[i]["entity_properties"].get("classname")!="func_detail"):
        v=M.verts(e); lo,hi=v.min(0),v.max(0)
        if hi[2]-lo[2]>20 and min(hi[0]-lo[0],hi[1]-lo[1])<20 and len(v)<=8: B.append((lo,hi,"mesh %d"%i))
SKIP=("door_leaf","open_bay","light_","sign_","clock","curtain","exit_sign","_frame","plant_","shrub_viburnum","overpass_metal_door01")
for e in E:
    p=e["entity_properties"]; m=str(p.get("model",""))
    if p.get("classname")=="prop_static" and p.get("solid","6")!="0" and m.startswith("models/shared/") and not any(s in m for s in SKIP):
        o=np.array(e["origin"]); B.append((o-[12,12,0],o+[12,12,60],m.split("/")[-1]))     # small box around the prop's foot: catches furniture in the way
bad=[]
for d in D:
    p=d["entity_properties"]; w=W[p["model"].split("/")[-1][:-5]]; h=np.array(d["origin"]); y0=math.radians(d["angles"][1]); sgn=-1 if p["opendir"]=="1" else 1
    hit=set()
    for a in range(5,91,5):
        t=y0+sgn*math.radians(a); u=np.array([-math.sin(t),math.cos(t),0])
        for r in np.arange(8,w-2,6):
            q=h+u*r+[0,0,40]
            for lo,hi,n in B:
                if (lo<q).all() and (q<hi).all() and not (lo[2]<h[2]+2 and hi[2]<h[2]+30): hit.add((n,a))
    if hit: bad.append((p["targetname"],tuple(np.round(h)),sorted(hit,key=lambda x:x[1])[:3]))
for b in bad: print("BLOCKED",*b)
assert not bad, f"{len(bad)} of {len(D)} leaves cannot swing fully"
print("OK",len(D),"leaves")
