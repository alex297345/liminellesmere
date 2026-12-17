"""Area 9: the three courtyards and the corridors round them, sports shed walk, faded mural wall, timber porch close up."""
from school_03_north import wall
def build(M):
    E=M.ids; c,pv,w,red,cr,g="concrete_agg","paving_dark","white_paint","painted_red","cream_panel","galvanised"
    mesh=lambda i:i in E and E[i].type=="CMapMesh"; mats=lambda i:E[i]["meshData"]["materials"]
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def area(x0,x1,y0,y1,z0=-60,z1=500): return [i for i in list(E) if mesh(i) and (lambda a,b:a[0]>=x0 and b[0]<=x1 and a[1]>=y0 and b[1]<=y1 and a[2]>=z0 and b[2]<=z1)(*box_of(i))]
    def repaint(ids,*rules):
        for i in ids:
            for old,new,rep in rules:
                if mesh(i) and any(old in m and "shared" not in m for m in mats(i)): M.paint(i,new,rep,old=old,maybe=True)
    # ======== materials the courtyards share ========
    repaint(list(E),("inferno_plaster_05_red",red,128))                          # the round of corridor posts
    for i in list(E):
        if mesh(i) and any("cobblestone_wet_blend_1" in m for m in mats(i)) and any("dirt_ground" in m for m in mats(i)): repaint([i],("carpet001",c,128),("cobblestone",c,128),("dirt_ground","woodchip",80))
    for i in(14,18,19,25,1252,1256,1257,1259): repaint([i],("wood_planks","deck_grey",64))
    repaint([910],("wood_planks",c,192)); repaint([914,915],("wood_planks",pv,256))
    for x0,x1,y0,y1 in((-560,1460,-820,1360),(-620,1460,-5830,-3180),(2000,3950,-3820,-1480)): R=area(x0,x1,y0,y1); repaint(R,("vertigo_concretefloorc",c,192),("pwood1",cr,160))
    for x0,x1,y0,y1 in((224,608,-544,768),(224,608,-5088,-3904)): M.box((x0,y0,-4),(x1,y1,.6),pv,256)
    # ======== corridor walls: windows and doors looking into each courtyard ========
    used=[(e["origin"][0],e["origin"][1]) for e in E.values() if e.type=="CMapEntity" and "origin" in e.a and "models/" in str(e["entity_properties"].get("model")) and "shared" not in str(e["entity_properties"].get("model")) and not any(k in str(e["entity_properties"].get("model")) for k in("light","bulb"))]
    def side(a0,a1,at,yaw,n,kinds=("wall_bay_151_a","wall_bay_151_b","wall_bay_151_half_l"),axis="y"):
        """window sections along a corridor, leaving out any the user has already filled with something"""
        s=(a1-a0)/n; pos=lambda t:(at,a0+t*s,0) if axis=="y" else (a0+t*s,at,0)
        for k in range(n+1): M.prop("wall_post",pos(k),yaw)
        for k in range(n):
            x,y,_=pos(k+.5)
            if any((abs(q[0]-x)<24 and abs(q[1]-y)<s/2) if axis=="y" else (abs(q[1]-y)<24 and abs(q[0]-x)<s/2) for q in used): continue
            M.prop(kinds[k%len(kinds)],(x,y,0),yaw)
    for x,yaw in((864,180),(-32,0)):
        side(-672,-46,x,yaw,4); side(134,1216,x,yaw,7); side(-5216,-4590,x,yaw,4); side(-4412,-3328,x,yaw,7)
    for x,yaw in((2528,0),(3424,180)): side(-3200,-2886,x,yaw,2); M.box((min(x,x+(1 if x<3000 else -1)*2),-2712,30),(max(x,x+(1 if x<3000 else -1)*2),-2648,176),cr,160)
    for i,n in((17,(1,0,0)),(5421,(-1,0,0)),(1255,(1,0,0)),(1254,(-1,0,0)),(913,(1,0,0)),(912,(-1,0,0)),(1253,(0,1,0)),(1258,(0,-1,0)),(911,(0,1,0))): M.paint(i,cr,160,normal=n,maybe=True)
    side(-544,1376,-5344,90,12,axis="x"); side(2016,3936,-3328,90,12,("wall_bay_151_a","wall_bay_151_ribbed","wall_bay_151_b"),"x")
    for i in(1197,1198,1199,1235,1236,1069,922,924): repaint([i],("woodsiding",cr,160))
    repaint([1200],("italy_roof","roof_red",64),("inferno_shop",w,128))
    # ======== front courtyard: the two round trees on the photo ========
    for x,y,r in((380,-4160,0),(505,-4345,140)):
        M.box((x-36,y-36,-4),(x+36,y+36,16),c,128); M.box((x-30,y-30,10),(x+30,y+30,17),"woodchip",80); M.prop("tree_young",(x,y,16),r)
    for n,x,y,r in(("tree_young",672,300,0),("tree_young",664,-420,90),("tree_young",160,-600,200),("tree_young",664,-4960,30)): M.prop(n,(x,y,44),r)
    # ======== sports shed walk: red posts, sapling bed, hedge bed with its chain (0:09 to 0:47) ========
    repaint(range(2951,2958),("hr_metal",red,128)); repaint([2287,2878],("woodchip_ground","woodchip",80))
    for x in range(-1990,-1184,160): M.box((x,-1326,119),(x+160 if x+160<-1184 else -1184,-1314,128),red)
    M.box((-2036,-1334.5,127),(-1180,-1331.8,137),red); M.box((-1920,-1320,-4),(-1184,-1186,.7),c,192); M.box((-1184,-1330,-4),(-1010,-1186,.7),c,192)
    for x0,x1 in((-1918,-1572),(-1476,-1186)):
        M.box((x0,-1400,-4),(x1,-1398,16),red); M.beam((x0,-1322,4),(x1,-1322,4),6,10,"timber_grey")
        for x in(x0,x1): M.beam((x,-1398,4),(x,-1322,4),6,10,"timber_grey")
    for k,x in enumerate((-1860,-1770,-1660)): M.prop("tree_sapling",(x-12,-1367,0),k*110)
    for x in(-1366,-1250): M.prop("hedge_green",(x,-1362,0),90)
    for n,x,y,r in(("plant_tussock",-1440,-1352,80),("plant_grass_gold",-1452,-1350,60)): M.prop(n,(x,y,0),r)
    q=[(-1472+96*k,-1318) for k in range(4)]
    for (a,y),(b,_) in zip(q,q[1:]):
        P=[(a+(b-a)*t/4,y,24-9*(1-(t/2-1)**2)) for t in range(5)]; [M.beam(p,r,1.2,1.2,g) for p,r in zip(P,P[1:])]
    def leaf(x0,x1,y):                                                          # glazed white door standing open against the wall
        M.box((x0,y-2,2),(x1,y+2,92),w); M.box((x0+6,y-2.6,40),(x1-6,y+2.6,84),"glass_pale",64); M.box((x0+6,y-2.4,10),(x1-6,y+2.4,32),cr,160)
    leaf(-1619,-1574,-1396); leaf(-1474,-1429,-1396)
    for x in(-1574,-1478): M.box((x,-1401,0),(x+4,-1397,96),w)
    # ======== faded mural on the end wall by the ramp (0:56) ========
    for i in area(-560,1500,-1335,-795,-60,200):
        a,b=box_of(i)
        if a[0]<-530 and (b-a)[1]>100: M.paint(i,"mural_faded",256,normal=(-1,0,0),maybe=True)
    # ======== timber porch: rising roof, honey plywood panels, glass over, pigeonholes inside (51:40 to 51:52) ========
    old=[i for i in area(-1600,-1570,-2492,-2300,-5,130) if i>9332]+[i for i in(5029,) if i in E]+[i for i in area(-1800,-1570,-2500,-2370,-5,130) if i<9332]; old+=[i for i,e in E.items() if e.type=="CMapEntity" and "breakable_glass_01" in str(e["entity_properties"].get("model")) and -1800<e["origin"][0]<-1570 and -2500<e["origin"][1]<-2320]; M.remove(*old)
    ya,yb,za,zb=-2496,-2304,170,139; R=lambda y:za+(zb-za)*(y-ya)/(yb-ya); x0,x1=-1800,-1576
    M.poly([(X,Y,R(Y)+d) for d in(0,5) for X,Y in((x0-26,ya-26),(x1+26,ya-26),(x1+26,yb),(x0-26,yb))],[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],["corrugated_grey"]*6,64)
    for x in(x0,x1-6): M.beam((x+3,ya-20,R(ya-20)-5),(x+3,yb,R(yb)-5),5,9,g)
    M.box((x0-30,ya-30,-4),(x1+30,yb,.8),c,192)
    for x in(x0,x1):
        s=-1 if x==x1 else 1; X=sorted((x,x+s*4)); Y=[ya,(ya+yb)/2,yb-4]
        for a,b in zip(Y,Y[1:]):
            for z0,z1 in((6,50),(54,98)): M.box((X[0]+1,a+4,z0),(X[1]-1,b,z1),"ply_honey",96)
            M.poly([(q,y,z) for q in(X[0]+1.6,X[1]-1.6) for y,z in((a+4,104),(b,104),(b,R(b)-9),(a+4,R(a+4)-9))],[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],["glass_pale"]*6,64)
        for y in Y: M.box((X[0]-1,y,0),(X[1]+1,y+4,R(y+4)-8),w)
        for z in(2,50,98): M.box((X[0]-.5,ya,z),(X[1]+.5,yb,z+4),w)
    for a,b in((x0+4,x0+34),(x1-34,x1-4)): M.box((a,ya,4),(b,ya+4,98),w); M.box((a+4,ya+1,104),(b-4,ya+3,R(ya)-12),"glass_pale",64); [M.box((q,ya-1,0),(q+4,ya+5,R(ya)-8),g) for q in(a,b-4)]
    wood="timber_brown"; M.box((x0+6,ya+30,6),(x0+9,yb-10,92),wood,64)
    for k in range(5): z=6+k*21; M.box((x0+9,ya+30,z),(x0+30,yb-10,z+2.4),wood,64)
    for k in range(8): y=ya+30+k*(yb-10-ya-32)/7; M.box((x0+9,y,6),(x0+29.5,y+2.2,92),wood,64)
    # ======== field sheds: weatherboard walls and slate roofs, block wall, gravel bed (51:52) ========
    for i in area(-2990,-2400,-3460,-2050,-10,240):
        if i>9332: [M.paint(i,"siding",64,old="cream_panel",maybe=True),M.paint(i,"roof_slate",96,old="corrugated_grey",maybe=True)]
    M.paint(1873,"concrete_block",64,old="concrete_agg",maybe=True); M.paint(1873,"gravel",128,old="woodchip",maybe=True)
