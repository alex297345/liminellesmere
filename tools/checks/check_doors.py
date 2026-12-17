"""doors: swinging leaves exist and both states are used, the user's own two doors are unchanged, the deck library doors start open, no old leaf props left in a swinging doorway"""
import sys,os,collections; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); E=[e for e in M.ids.values() if e.type=="CMapEntity"]; P=lambda e:e["entity_properties"]
D=[e for e in E if P(e).get("classname")=="prop_door_rotating"]
c=collections.Counter((P(e)["model"].split("/")[-1][:-5],P(e)["spawnpos"]) for e in D); print(dict(c))
assert sum(P(e).get("tf2_state")=="open" for e in D)>10 and sum(P(e).get("tf2_state")=="closed" for e in D)>10
assert all("/shared/door_leaf_" in P(e)["model"] and "hidden" not in P(e)["model"] for e in D), "a door that is not one of the white doors"
U=[e for e in D if "door_leaf_wide" in P(e)["model"]]; assert len(U)==2 and sorted(P(e)["targetname"] for e in U)==["libdoor3","libdoor4"], "library doors"
assert not [e for e in E if "overpass_metal_door01" in str(P(e).get("model","")) or "metal_door_003_window" in str(P(e).get("model",""))], "old metal door parts left"
L=[e for e in D if "door_leaf_library_doors" in P(e)["model"] and abs(e["origin"][1]+1312)<60]; assert len(L)==2 and all(P(e).get("tf2_state")=="open" for e in L), "deck library doors"
assert all(P(e).get("tf2_state") in("open","closed") for e in D if "/shared/" in P(e)["model"])
names=collections.Counter(P(e)["targetname"] for e in D if "/shared/" in P(e)["model"]); assert all(v in(1,2) for v in names.values())
assert not [e for e in E if any(m in str(P(e).get("model","")) for m in("/room_doors.vmdl","/hall_doors_wide.vmdl","/hall_doors_narrow.vmdl","/library_doors.vmdl"))and e["scales"]==(1.,1.,1.)], "old double door props left"
print("OK",len(D),"doors")

# open leaves stand open the way they are allowed to swing; every pane of door glass has a door of its own to ride on
assert all(P(e)["spawnpos"]=="0" for e in D), "no door may use the starts-open setting: such a leaf cannot be closed again"
assert all(P(e)["targetname"].startswith("odoor_")==(P(e).get("tf2_state")=="open") for e in D if "/shared/" in P(e)["model"] and not P(e)["targetname"].startswith("libdoor")), "doors meant to stand open must be named odoor_*"
O=[e for e in E if P(e).get("classname")=="logic_auto"]; assert len(O)==1 and len(O[0]["connectionsData"])==2 and all(c["targetName"]=="odoor_*" and c["inputName"]=="Open" for c in O[0]["connectionsData"]), "the opener for the odoor_* doors is missing"
assert max(names.values())==1, "two door leaves share a name: their glass would hang on one of them"
G=[P(e)["parentname"] for e in E if "/glasswin/" in str(P(e).get("model","")) and P(e).get("parentname")]; assert len(G)==len(set(G)) and set(G)<=set(names), "door glass without its own door"
print("OK door pairs")
