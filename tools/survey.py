import sys, collections; sys.path.insert(0, r"C:/Users/alex2/tf2-mapping/tools")
from dmx9 import load
els = load(sys.argv[1]); print(len(els), "elements"); print(collections.Counter(e.type for e in els).most_common(40))
seen=set()
for e in els:
    if e.type.startswith(("CMap","CDmePolygon","CMapMesh")) and e.type not in seen:
        seen.add(e.type); print("##", e.type); [print("   ",k,repr(v)[:150]) for k,v in e.items()]
