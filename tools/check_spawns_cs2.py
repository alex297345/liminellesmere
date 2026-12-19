"""python check_spawns_cs2.py [map.vmap]   every CS2 spawn must have free room for a player (32 x 32 x 72) and ground just below"""
import sys; from vmapedit import *; from paths import *
M=Map(sys.argv[1] if len(sys.argv)>1 else f"{CS_CONTENT}/maps/the_school.vmap"); S=[(i,e) for i,e in M.ids.items() if e.type=="CMapEntity" and e["entity_properties"].get("classname","").startswith(("info_player_","info_deathmatch","info_armsrace"))]; B=[]
for i,e in M.ids.items():
    if e.type!="CMapMesh" or (M.par[i].type=="CMapEntity" and not M.par[i]["entity_properties"].get("classname","").startswith(("func_detail","func_brush"))) or any("tools" in m or "/decal_" in m for m in e["meshData"]["materials"]): continue      # decal_: flat dirt overlays lying on the ground (school_21_look.py)
    F=[(P.mean(0),n/ (np.linalg.norm(n) or 1)) for _,_,P,n in M.faces(e)]; v=M.verts(e); B.append((i,v.min(0),v.max(0),F,len(v)))
bad=0
for i,e in S:
    o=np.array(e["origin"],float); lo,hi=o+(-16,-16,.05),o+(16,16,72); c=(lo+hi)/2; h=(hi-lo)/2
    hit=[j for j,a,b,F,n in B if n<=12 and (a<hi-.03).all() and (b>lo+.03).all() and all(np.dot(c-p,q)-np.abs(q)@h<-.03 for p,q in F)]
    if hit: bad+=1; print(e["entity_properties"]["classname"],[round(x) for x in o],"is inside",[(j,M.ids[j]["meshData"]["materials"][-1].split("/")[-1]) for j in hit[:3]])
print("spawns",len(S),"| blocked",bad)
