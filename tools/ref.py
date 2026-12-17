from srctools.bsp import BSP
b=BSP("F:/SteamLibrary/steamapps/common/Team Fortress 2/tf/maps/koth_viaduct.bsp"); seen={}
want=("koth","control_point","capture_area","gamerules","respawn","regenerate","logic_auto","teamspawn","item_","filter","round","observer","resupply")
import collections
print(collections.Counter(e["classname"] for e in b.ents.entities).most_common(60))
for e in b.ents.entities:
    c=e["classname"]; m=e["model"]
    if any(w in c for w in want) or any(w in m for w in("resupply","cap_point")):
        k=(c,m if "models/" in m else ""); seen[k]=seen.get(k,0)+1
        if seen[k]>1: continue
        print("##",c,dict((a,v) for a,v in e.items())); [print("    OUT",o.output,o.target,o.input,o.params,o.delay,o.times) for o in e.outputs]
