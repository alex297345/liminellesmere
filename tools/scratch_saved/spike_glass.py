"""THROWAWAY spike: B block left wing glass -> func_shatterglass, one working door with shatter glass parented. Edits the_school.vmap in place (school_build.py restores it)."""
import sys; sys.path.insert(0,"."); from vmapedit import *; import numpy as np; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); T=M.ids[1806]
def bent(cls,kv,meshes):
    e=M.clone(T); p=e["entity_properties"]
    for k in list(p.a): del p.a[k]
    for k,v in dict(classname=cls,targetname="",**kv).items(): p.add(k,5,str(v))
    o=M.verts(M.ids[meshes[0]]).mean(0); e["origin"]=tuple(map(float,o))
    for i in meshes: m=M.ids[i]; M.par[i]["children"].remove(m); e["children"].append(m); M.par[i]=e
    for i in meshes: M.ids[i]["meshData"]["materials"]=["materials/glass/glass_generic_shatter.vmat"]*len(M.ids[i]["meshData"]["materials"])
    return e
n=0
for i,e in list(M.ids.items()):
    if e.type=="CMapMesh" and M.par[i].type!="CMapEntity" and all("glass" in m for m in e["meshData"]["materials"]):
        v=M.verts(e); lo,hi=v.min(0),v.max(0)
        if -560<lo[0] and hi[0]<-20 and -680<lo[1] and hi[1]<1220:
            k=int(np.argmin(hi-lo)); c=(lo[k]+hi[k])/2; A=[j for j in range(3) if j!=k]
            P=[[0,0,0] for _ in range(4)]
            for q,(u,w) in enumerate(((lo[A[0]],lo[A[1]]),(hi[A[0]],lo[A[1]]),(hi[A[0]],hi[A[1]]),(lo[A[0]],hi[A[1]]))): P[q][k]=c; P[q][A[0]]=u; P[q][A[1]]=w
            M.remove(i); i=M.sheet(P,"glass_clear",64)["nodeID"]
            bent("func_shatterglass",dict(GlassThickness="0.6",GlassInFrame="1",GlassNavIgnore="1",SpawnInvulnerability="3",StartBroken="0",BreakShardless="0",DamageType="1"),[i]); n+=1
print("panes",n)
# the wing door at (-35,-129): take away its folded-back leaf, hang a swinging one
L=[i for i,e in M.ids.items() if e.type=="CMapEntity" and "door_single" in str(e["entity_properties"].get("model","")) and abs(e["origin"][0]+40)<30 and abs(e["origin"][1]+129)<80]
print("old leaves",[(i,M.ids[i]["origin"]) for i in L]); M.remove(*[i for i in L if M.ids[i]["origin"][0]<-30 or True][:1])
d=M.clone(M.ids[7851]); p=d["entity_properties"]; p["model"]="models/shared/door_leaf_single.vmdl"; p["targetname"]="spike_door"; p["opendir"]="1"; p["spawnpos"]="0"; p["spawnflags"]="8192"
d["origin"]=(-37.,-153.,32.); d["angles"]=(0.,0.,0.)
g=M.sheet([(-34.8,-142,98),(-34.8,-108,98),(-34.8,-108,132),(-34.8,-142,132)],"glass_clear",64); bent("func_shatterglass",dict(GlassThickness="0.6",GlassInFrame="1",GlassNavIgnore="1",parentname="spike_door",DamageType="1"),[g["nodeID"]])
M.save(f"{CS_CONTENT}/maps/the_school.vmap"); print("saved")
