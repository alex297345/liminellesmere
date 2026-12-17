"""vmapedit makes shatter glass (brush entity around a flat pane) and swinging doors that survive save and reload"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the.vmap"); a=M.sheet([(0,0,0),(0,10,0),(0,10,10),(0,0,10)],"glass_clear"); b=M.sheet([(20,0,0),(20,10,0),(20,10,10),(20,0,10)],"glass_clear")
e=M.brush_entity([a["nodeID"],b["nodeID"]],"func_shatterglass",GlassThickness="0.6")
d=M.door("door_leaf_single",(100,0,32),90,open=False,name="t_door")
T=os.environ.get("TEMP","/tmp")+"/check_vmapedit.vmap"; M.save(T); N=Map(T); os.remove(T)
E=[x for x in N.ids.values() if x.type=="CMapEntity" and x["entity_properties"].get("classname")=="func_shatterglass"]
assert len(E)==1 and len([c for c in E[0]["children"] if c.type=="CMapMesh"])==2, E
assert E[0]["entity_properties"]["GlassThickness"]=="0.6"
D=[x for x in N.ids.values() if x.type=="CMapEntity" and x["entity_properties"].get("classname")=="prop_door_rotating" and x["entity_properties"]["model"].endswith("door_leaf_single.vmdl")]
assert len(D)==1 and D[0]["entity_properties"]["spawnpos"]=="0" and D[0]["entity_properties"]["targetname"]=="t_door" and D[0]["angles"][1]==90
print("OK")
