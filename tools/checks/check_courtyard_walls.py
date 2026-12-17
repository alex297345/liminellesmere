"""A and B block courtyard walls (x -32 and 864, and A block's top row y -5344) have no windows; their doors stay; the street side keeps its windows"""
import sys,os,re,numpy as np; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap")
def on(axis,v,r0,r1): return [e for e in M.ids.values() if e.type=="CMapEntity" and abs(e["origin"][0 if axis=="x" else 1]-v)<12 and r0<e["origin"][1 if axis=="x" else 0]<r1]
mdl=lambda e:str(e["entity_properties"].get("model",""))
WIN=r"open_bay(166)?_(a|b|half|ribbed)|wall_bay_\d+_(a|b)"
S=[e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="func_shatterglass"]
def glass_on(axis,v,r0,r1):
    out=[]
    for e in S:
        P=M.verts(e["children"][0]); c=P.mean(0); k=0 if axis=="x" else 1
        if abs(c[k]-v)<14 and r0<c[1-k]<r1 and np.ptp(P[:,k])<1: out.append(e)
    return out
for dy in(0,-4544):
    for x in(-32,864):
        L=on("x",x,-700+dy,1000+dy); bad=[mdl(e).split("/")[-1] for e in L if re.search(WIN,mdl(e))]; assert not bad,(x,dy,bad)
        assert sum(bool(re.search(r"single|door",mdl(e))) for e in L)>=2, ("doors gone",x,dy)
        g=glass_on("x",x,-700+dy,1000+dy); assert all(e["entity_properties"].get("parentname") for e in g), ("window glass left",x,dy,len(g))
L=on("y",-5344,-560,1380); assert not [e for e in L if re.search(WIN,mdl(e))], "A top row windows left"
assert [e for e in on("y",-5728,-560,1380) if "open_bay" in mdl(e) and "plain" not in mdl(e)], "street side lost its windows"
print("OK")
