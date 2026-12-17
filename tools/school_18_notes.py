"""The user's notes 101 to 117 (2026-12-17, made while playing TF2). Runs after school_16 and before the finishing steps."""
import numpy as np; from rooms import light
PLANTS=("plant_","shrub_","bush_","tree_","hedge_","groundcover_")
def build(M):
    E=M.ids; c="concrete_agg"; ent=lambda e:e.type=="CMapEntity"
    model=lambda e:str(e["entity_properties"].get("model","")).split("/")[-1][:-5] if ent(e) else ""
    def gone(name,x,y,r=40):
        L=[i for i,e in list(E.items()) if model(e)==name and abs(e["origin"][0]-x)<r and abs(e["origin"][1]-y)<r]; assert L,("nothing to remove",name,x,y); M.remove(*L)
    BX={i:(lambda v:(v.min(0),v.max(0)))(M.verts(e)) for i,e in E.items() if e.type=="CMapMesh"}
    # ---- 111, 117: trees too close to an entrance ----
    gone("tree_conifer",4120,-3300); gone("tree_conifer",-560,-1980)
    # ---- 103: concrete, not bark, in front of the steel steps ----
    M.box((1440,-5352,-4),(1560,-5222,2.7),c,128)
    # ---- 104, 106: plants standing on bare asphalt by the shelter and in the bus bay get a kerbed bed of bark ----
    def ground(x,y):
        best=None
        for i,(a,b) in BX.items():
            if a[0]<=x<=b[0] and a[1]<=y<=b[1] and -1<b[2]<12 and (best is None or b[2]>best[0]): best=(b[2],set(m.split("/")[-1][:-5] for m in E[i]["meshData"]["materials"])) if i in E else best
        return best[1] if best else set()
    P=[e for e in E.values() if ent(e) and model(e).startswith(PLANTS) and 2200<e["origin"][0]<4900 and -5700<e["origin"][1]<-5050 and e["origin"][2]<4 and not ground(*e["origin"][:2])&{"woodchip","grass_lawn"}]
    G=[]
    for e in P:                                                     # plants within 150 of each other share a bed
        o=np.array(e["origin"][:2]); g=next((g for g in G if any(np.hypot(*(o-np.array(q["origin"][:2])))<150 for q in g)),None); g.append(e) if g else G.append([e])
    for g in G:
        O=np.array([q["origin"][:2] for q in g]); r=58 if any(model(q).startswith(("tree_","hedge_")) for q in g) else 34; x0,y0=O.min(0)-r; x1,y1=O.max(0)+r
        for a,b in(((x0,y0),(x1,y0+6)),((x0,y1-6),(x1,y1)),((x0,y0+6),(x0+6,y1-6)),((x1-6,y0+6),(x1,y1-6))): M.box((*a,-2),(*b,10),c,96)
        M.box((x0+6,y0+6,-2),(x1-6,y1-6,7),"woodchip",80); M.count("plant beds added")
        for q in g: q["origin"]=(q["origin"][0],q["origin"][1],7.)
    # ---- 105: New Zealand flag on the flagpole ----
    M.prop("flag_nz",(3112,-5058,276),0)
    # ---- 109, 107, 110: the building by the bus bay. Its door and steps leave the south side for the east end, with a path round to them ----
    for e in E.values():
        if model(e)=="wall_bay_door" and abs(e["origin"][0]-4718)<3 and abs(e["origin"][1]+4518)<3: e["entity_properties"]["model"]="models/shared/wall_bay_151_b.vmdl"; M.count("door bay made a window bay")
    L=[i for i,(a,b) in BX.items() if i in E and a[0]>4650 and b[0]<4786 and a[1]>-4630 and b[1]<-4525 and b[2]<40]; assert len(L)==3,L; M.remove(*L)
    X=5074; y=-4160; w="white_paint"
    M.prop("door_single",(X+1.5,y,32),0)
    for a,b in(((X,y-33,32),(X+7,y-29,146)),((X,y+29,32),(X+7,y+33,146)),((X,y-33,143),(X+7,y+33,147))): M.box(a,b,w,64)
    M.box((X+2,y-44,-4),(X+60,y+44,32),c,128); [M.box((X+60+14*k,y-44,-4),(X+74+14*k,y+44,24-8*k),c,128) for k in range(3)]
    for s in(-1,1):                                                 # handrails down the steps
        M.box((X+56,y+s*42-2,32),(X+60,y+s*42+2,72),w,64); M.box((X+98,y+s*42-2,0),(X+102,y+s*42+2,44),w,64); M.beam((X+58,y+s*42,70),(X+100,y+s*42,42),3,5,w)
    M.box((4484,-4023,-4),(5200,-3923,1.7),c,128); M.box((X+2,-4250,-4),(5200,-4023,1.7),c,128)
    # ---- 116: the covered way between the hall and the next building was unlit ----
    for x in(-1850,-1650,-1450,-1270): light(M,(x,-1252,112),900); M.prop("light_trough",(x,-1252,126),90)
    # ---- 119: the roof over the library deck had nothing under its outer corners ----
    for x in(-70,332): M.box((x,-1496,0),(x+8,-1488,158),"painted_red",64)
    # ---- 101: the paths join up and run through to the courts; the fence opens for them ----
    M.box((1957,2168,-4),(2032,2899,1.7),c,128); M.box((2032,2700,-4),(2400,2770,1.7),c,128)
    gone("chainlink_120",1927,2897,8); gone("chainlink_120",2047,2897,8)
