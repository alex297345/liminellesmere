"""THROWAWAY: the six lowest windows of A block's west wall (x -541): alternate clear and Valve-example glass, for a test build"""
import sys,re,json; sys.path.insert(0,"."); from vmapedit import *; from paths import *; import glass_windows as g
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); P=[]
for e in M.ids.values():
    m=str(e["entity_properties"].get("model","")) if e.type=="CMapEntity" else ""
    if "/glasswin/" in m and abs(e["origin"][0]+541)<5 and abs(e["origin"][2]-108)<6: P.append((e["origin"][1],e,m))
P.sort(key=lambda x:x[0]); out=[]
for k,(y,e,m) in enumerate(P[:6]):
    w,h=map(int,re.search(r"glasswin_(\d+)x(\d+)",m).groups()); st="valve" if k%2 else "clear"
    e["entity_properties"]["model"]=g.window_model(w,h,st); out.append(dict(y=y,mat=st))
g.compile_all(); M.save(f"{CS_CONTENT}/maps/the_school.vmap"); json.dump(out,open(sys.argv[1],"w")); print(out)
