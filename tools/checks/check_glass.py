"""every see-through pane in the_school.vmap breaks: windows are clear window models (glass_windows.py, compiled), door glass is func_shatterglass (one flat face, Valve's shatter material) on a door; no Valve breakable props left, no doubled panes"""
import sys,os,re,numpy as np; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); SEE={"materials/shared/glass_clear.vmat","materials/shared/glass_pale.vmat"}
loose=[i for i,e in M.ids.items() if e.type=="CMapMesh" and set(e["meshData"]["materials"])<=SEE and np.sort(np.ptp(M.verts(e),0))[1]>=4]
assert not loose, f"{len(loose)} see-through panes are not shatter glass"
assert not [e for e in M.ids.values() if e.type=="CMapEntity" and "breakable" in str(e["entity_properties"].get("model","")).split("/")[-1]], "Valve breakable panes left"
S=[e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="func_shatterglass"]
for e in S:
    m=e["children"][0]; assert len(e["children"])==1 and len(M.verts(m))==4 and m["meshData"]["materials"]==["materials/glass/glass_generic_shatter.vmat"], "pane not one flat face"
    assert e["entity_properties"].get("tf2_breakable") in("0","1")
R=[(np.round(M.verts(e["children"][0]).min(0)),np.round(M.verts(e["children"][0]).max(0))) for e in S]
dup=sum(1 for a in range(len(R)) for b in range(a+1,len(R)) if np.abs(R[a][0]-R[b][0]).max()<3 and np.abs(R[a][1]-R[b][1]).max()<3)
assert not dup, f"{dup} doubled panes"
assert all(e["entity_properties"].get("parentname") for e in S), "shatter glass outside a door: windows should be window models"
Wn=[e for e in M.ids.values() if e.type=="CMapEntity" and "/glasswin/" in str(e["entity_properties"].get("model",""))]
miss={e["entity_properties"]["model"] for e in Wn if not os.path.exists(f"{CS_GAME}/{e['entity_properties']['model']}_c")}
assert Wn and not miss, f"window models not compiled: {sorted(miss)[:5]}"
O=[(round(e["origin"][0]),round(e["origin"][1]),round(e["origin"][2])) for e in Wn]; assert len(O)==len(set(O)), "doubled windows"
Dg=[e for e in Wn if e["entity_properties"].get("parentname")]; assert not S and len(Dg)>50, "door glass should be clear window models on the doors"
print("OK",len(Wn),"windows, of which",len(Dg),"in doors")
