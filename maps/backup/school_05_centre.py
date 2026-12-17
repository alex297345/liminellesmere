"""Area 5: library front, deck and shade sail, covered walkways, steel canopy, lawn and gardens."""
from school_03_north import wall, rail
def build(M):
    E=M.ids; mesh=lambda i:i in E and E[i].type=="CMapMesh"; mats=lambda i:E[i]["meshData"]["materials"]
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def area(x0,x1,y0,y1,z0=-60,z1=500): return [i for i in list(E) if mesh(i) and (lambda a,b:a[0]>=x0 and b[0]<=x1 and a[1]>=y0 and b[1]<=y1 and a[2]>=z0 and b[2]<=z1)(*box_of(i))]
    def repaint(ids,rules):
        for i in ids:
            for old,new,rep in rules:
                if mesh(i) and any(old in m and "shared" not in m for m in mats(i)): M.paint(i,new,rep,old=old,maybe=True)
    prop=lambda i:E[i]["entity_properties"].get("model","").split("/")[-1][:-5] if E[i].type=="CMapEntity" else ""
    at=lambda i:E[i]["origin"]
    # ---- plain concrete everywhere that still has the old material ----
    for i in list(E):
        if mesh(i) and any("baggage_concrete_floor" in m for m in mats(i)):
            a,b=box_of(i); flat=b[2]<1 and (b-a)[:2].max()>300; M.paint(i,"asphalt" if flat else "concrete_agg",256 if flat else 192,old="baggage_concrete_floor",maybe=True)
    # ---- clear placeholders ----
    kill=[i for i in list(E) if 7874<=i<=7897 or 8328<=i<=8330 or 8348<=i<=8387 and mesh(i)]
    for i in list(E):
        n=prop(i)
        if not n: continue
        x,y,z=at(i)
        if n.startswith("metal_railing") and (-700<x<360 and -1900<y<-790 or 1640<x<2130 and -1330<y<-790): kill.append(i)
        elif n.startswith("inferno_shop_front_152") and (abs(x+57)<4 or abs(x-329)<4) and -1500<y<-1320: kill.append(i)
        elif n in("dust_railing_e_end","railing_stairs2","park_bench_1") and -70<x<700 and -1900<y<-1300: kill.append(i)
        elif n.startswith("hedge_128a") and 1000<x<2130 and -1480<y<-1200: kill.append(i)
        elif n.startswith("metal_door_005") and 190<x<320: kill.append(i)
    M.remove(*[i for i in set(kill) if i in E],*[i for i in(2263,2264,2273,2274,2275,2276,1853,1855,5481,7510) if i in E])
    # ---- library walls and front ----
    M.remove(*[i for i in(3322,3323) if i in E])
    for i in area(-550,1470,-1330,-795): 
        a,b=box_of(i); w=any("woodsiding" in m for m in mats(i))
        if not w: continue
        if b[1]<=-1290 and (b-a)[1]<20: M.paint(i,"cream_panel",160,normal=(0,-1,0),maybe=True)
        if a[1]>=-820 and (b-a)[1]<20: M.paint(i,"cream_panel",160,normal=(0,1,0),maybe=True)
        if a[0]>=1410 and (b-a)[0]<20: M.paint(i,"cream_panel",160,normal=(1,0,0),maybe=True)
        if b[0]<=-520: M.paint(i,"cream_panel",160,normal=(-1,0,0),maybe=True)
        if a[0]>1440 or 8270<=i<=8273 or i==7820: repaint([i],(("woodsiding","white_paint",64),))
    X=[1424-158*k for k in range(13)]+[-540]; X=X[:11]+[-314,-540]
    for x in X: M.prop("wall_post",(x+(4 if x>-540 else 0),-1312,0),270)
    kind={0:"ribbed",1:"open",2:"a",3:"open",4:"open",5:"b",6:"a",8:"b",9:"ribbed"}
    for k,t in kind.items(): M.prop("wall_bay_151_"+t,((X[k]+X[k+1])/2+4,-1312,0),270)
    M.prop("wall_bay_151_a",(-427,-1312,0),270); M.paint(7898,"painted_red",128,normal=(0,-1,0),maybe=True); M.paint(7899,"painted_red",128,old="metal_basic_1")
    for x in(-57,329): M.prop("glazed_screen_163",(x,-1409,33))
    M.prop("library_doors",(256,-1312,33),270); repaint([7515],(("italy_roof","roof_yellow",64),("inferno_shop","cream_panel",128)))
    # ---- deck, its steps and ramp ----
    for i in range(7525,7532): M.paint(i,"deck_grey",64)
    for i in(7540,7541,7610,7611,7613): M.paint(i,"concrete_agg",128)
    g="galvanised"
    for a,b in(((-143,-1822,33),(174,-1822,33)),((174,-1822,33),(174,-1700,33)),((-62,-1726,33),(-62,-1506,33)),((-143,-1822,33),(-143,-1730,33)),((-143,-1730,33),(-143,-1402,10)),((-66,-1726,33),(-66,-1402,10)),((-229,-1318,10),(-66,-1318,10)),((-229,-1318,10),(-229,-1402,10)),((-229,-1402,10),(-229,-1760,0)),((181,-1690,33),(181,-1836,1)),((282,-1690,33),(282,-1836,1))): rail(M,a,b,g,74)
    M.prop("shade_sail",(790,-1640,0)); M.prop("picnic_table_oct",(592,-1518,33),0); M.prop("picnic_table_oct",(846,-1452,33),12); M.prop("picnic_table_long",(1120,-1640,0),86)
    for i in list(E):                                                         # keep the user's picnic on the table, at its new height
        if prop(i) in("chicken","chicken_roasted","food_hotdog_1","food_container_box_1","italy_food_fish_01","italy_food_fish_02","food_pile02") and 500<at(i)[0]<700 and at(i)[2]>55: x,y,z=at(i); E[i]["origin"]=(x,y,z+5.7)
    # ---- garden beds ----
    for i in(1580,1581,5473,5477,7509,7934):
        if mesh(i): repaint([i],(("dirt_ground","woodchip",80),("carpet001","timber_grey",64),("cobblestone","timber_grey",64),("plywood","timber_grey",64)))
    for x in(1082,1198,1314): M.prop("hedge_block",(x,-1376,4),90)
    M.prop("hedge_block",(1498,-1412,4),90)
    for y in(-1450,-1342,-1234): M.prop("hedge_block",(2060,y,6),0)
    for x,y,a in((1650,-1762,0),(1686,-1746,80),(1664,-1726,150)): M.prop("plant_tussock",(x,y,6),a)
    for x,y in((-300,-1450),(-470,-1440)): M.prop("bush_clipped",(x,y,0))
    for x,y,a in((-390,-1500,0),(-350,-1420,60),(-500,-1520,120)): M.prop("plant_tussock",(x,y,6),a)
    # ---- red-framed covered walkways ----
    R=[i for i in list(E) if mesh(i) and any("plywood02" in m for m in mats(i)) and (lambda a,b:1370<a[0] and b[0]<2112 and -1645<a[1] and b[1]<-795)(*box_of(i))]
    for i in R: M.paint(i,"painted_red",128)
    B=[i for i in list(E) if mesh(i) and any("hr_metal_panel_002" in m for m in mats(i)) and (lambda a,b:1370<a[0] and b[0]<2112 and -1645<a[1] and b[1]<-655)(*box_of(i))]
    for i in B:
        a,b=box_of(i)
        if E[i]["angles"]==(0.,0.,0.) and len(M.verts(E[i]))==8 and (b-a)[2]<5: M.resize(i,(a[0],a[1],a[2]-2),(b[0],b[1],b[2]+2))
        M.paint(i,"white_paint",128)
    for i in(5357,5358,8265): M.paint(i,"cream_panel",160)
    for a,b in(((1852,-1636),(1852,-804)),((2020,-1500),(2020,-804)),((1376,-804),(2020,-804)),((1852,-1636),(2110,-1636)),((2020,-1500),(2110,-1500)),((1376,-676),(1860,-676))): M.beam((*a,170),(*b,170),4,9,"painted_red")
    for y in range(-1500,-800,130): M.beam((1852,y,171),(2020,y,171),4,7,"painted_red")
    for x in range(1440,1850,104): M.beam((x,-804,171),(x,-676,171),4,7,"painted_red")
    for a,b in(((1756,-1059,32),(1756,-1315,0)),((1756,-954,32),(1756,-1059,32)),((1756,-954,32),(1850,-954,32)),((1650,-868,32),(1650,-950,8)),((1650,-804,32),(1650,-868,32)),((2116,-950,32),(2116,-694,0)),((2116,-1055,32),(2116,-950,32)),((2024,-1055,32),(2116,-1055,32)),((-664,-806,32),(-664,-1146,0)),((-549,-830,32),(-549,-1146,0))): rail(M,a,b,g,74)
    # ---- grey steel canopy from the corridor steps to the south steps ----
    def canopy(x0,x1,y0,y1,z,n):
        M.prism([(x0,z),(x1,z+14),(x1,z+18),(x0,z+4)],y0,y1,["corrugated_grey"]*4,g,64)
        for x,h in((x0+26,z),(x1-26,z+12)): M.beam((x,y0+4,h-5),(x,y1-4,h-5),5,9,g)
        for k in range(n+1):
            y=y0+14+(y1-y0-28)*k/n; M.beam((x0+6,y,z-3),(x1-6,y,z+9),4,7,g)
            for x,h in((x0+26,z),(x1-26,z+12)): M.box((x-3,y-3,0),(x+3,y+3,h-4),g); M.box((x-15,y-15,-2),(x+15,y+15,1.2),"concrete_agg")
    canopy(1500,1772,-3118,-1868,150,7); canopy(1520,1866,-1874,-1492,166,2)
    # ---- ramp beside the classroom gable, with its side door ----
    c="concrete_agg"; M.poly([(1404,-3200,0),(1480,-3200,0),(1480,-2800,0),(1404,-2800,0),(1404,-3200,32),(1480,-3200,32)],[[0,3,2,1],[4,5,2,3],[0,1,5,4],[1,2,5],[0,4,3]],[c]*5,128)
    M.prism([(1480,-2),(1490,-2),(1490,62),(1480,62)],-3200,-2990,[c]*4,c,128); M.poly([(1480,-2990,0),(1490,-2990,0),(1490,-2800,0),(1480,-2800,0),(1480,-2990,62),(1490,-2990,62),(1490,-2800,30),(1480,-2800,30)],[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[c]*6,128)
    rail(M,(1476,-3196,40),(1476,-2804,8),g,80); rail(M,(1408,-3196,32),(1408,-2960,13),g,80)
    M.box((1376,-2900,0),(1404,-2820,24),c,128); M.box((1375,-2890,24),(1379,-2834,122),"white_paint"); M.box((1378,-2880,70),(1380.4,-2844,114),"glass_pale",64)
    # ---- lawn side of the long classroom wing ----
    for n in((0,1,0),(1,0,0),(-1,0,0)): M.paint(1258,"cream_panel",160,normal=n)
    wall(M,-540,1372,-2682,90,11,166,{4:"wall_bay_166_ribbed",8:"wall_bay_166_ribbed"})
    M.paint(1408,"cream_ribbed",64); M.paint(1408,"cream_panel",160,normal=(0,0,-1),maybe=True); [M.paint(1408,"cream_panel",160,normal=(s,0,0),maybe=True) for s in(1,-1)]; M.paint(1408,"painted_red",128,normal=(0,1,0),maybe=True)
    M.box((-544,-2682,-4),(1400,-2610,.6),c,128); M.slab([(-900,-2610),(1435,-2610),(1435,-2481),(-900,-2481)],-4,.4,"asphalt",256)
    for i in(2257,2258,2259): M.paint(i,"asphalt",256)                          # the lawn below replaces these strips of grass
    # U-shaped lawn from the user's marked-up plan (reference/centre_plan_user.png); the notch is paved and holds the handball court
    u=290                                                                     # the user: the U is the same width all the way round
    for a0,b0 in(((560-u,-2190-u),(1082+u,-2190)),((1082,-2190),(1082+u,-1964)),((560-u,-2190),(560,-1964))): M.slab([a0,(b0[0],a0[1]),b0,(a0[0],b0[1])],-4,1.2,"grass_lawn",256)
    M.slab([(560,-2190),(1082,-2190),(1082,-1830),(560,-1830)],-4,.5,c,192); M.slab([(270,-1964),(560,-1964),(560,-1830),(270,-1830)],-4,.5,c,192)
    for n,x,y,a in(("tree_maple",1225,-2190,0),("tree_light",760,-2345,40),("tree_big",385,-2215,100),("tree_light",-330,-2190,200),("tree_conifer",-560,-1980,30)): M.prop(n,(x,y,0),a)
    for a,b in(((-420,-2280),(-240,-2280)),((-240,-2280),(-240,-2100)),((-240,-2100),(-420,-2100)),((-420,-2100),(-420,-2280))): M.beam((*a,9),(*b,9),11,18,"white_paint")
    M.box((-414,-2274,0),(-246,-2106,12),"woodchip",80)
    for n,x,y,a in(("picnic_table_long",960,-2345,20),("picnic_table_long",560,-2390,95),("bin_blue",-205,-2075,0)): M.prop(n,(x,y,0),a)
    # ---- handball court: eight boxes, two by four, between the deck and the lawn ----
    cx,cy,b=821,-2062,106
    for k in range(5): x=cx+(k-2)*b; M.beam((x,cy-b,.7),(x,cy+b,.7),3.2,1,"white_paint")
    for k in range(3): y=cy+(k-1)*b; M.beam((cx-2*b-1.6,y,.7),(cx+2*b+1.6,y,.7),3.2,1,"white_paint")
    # ---- cabbage trees and flax beside the corridor steps ----
    M.slab([(1880,-3190),(2012,-3190),(2012,-2820),(1880,-2820)],-4,4,"woodchip",80); [M.beam((*a,5),(*b,5),6,12,"timber_grey") for a,b in(((1880,-3190),(1880,-2820)),((1880,-2820),(2012,-2820)))]
    for x,y,a in((1944,-3104,0),(1940,-2990,120),(1944,-2890,230)): M.prop("tree_cabbage_tall",(x,y,2),a)
    for x,y,a in((1912,-3150,0),(1900,-3060,50),(1952,-3040,110),(1910,-2950,200),(1915,-2860,260)): M.prop("plant_flax",(x,y,3),a)
