"""Area 8: garden walk east of the yard building, canteen with its verandah and ramp, woodchip yard, classroom by the car park, sheds along the field."""
from school_03_north import wall, rail
def build(M):
    E=M.ids; c,pv,w,red,cr,g,G="concrete_agg","paving_dark","white_paint","painted_red","cream_panel","galvanised","grass_lawn"
    mesh=lambda i:i in E and E[i].type=="CMapMesh"; mats=lambda i:E[i]["meshData"]["materials"]
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def area(x0,x1,y0,y1,z0=-60,z1=500): return [i for i in list(E) if mesh(i) and (lambda a,b:a[0]>=x0 and b[0]<=x1 and a[1]>=y0 and b[1]<=y1 and a[2]>=z0 and b[2]<=z1)(*box_of(i))]
    def repaint(ids,*rules):
        for i in ids:
            for old,new,rep in rules:
                if mesh(i) and any(old in m and "shared" not in m for m in mats(i)): M.paint(i,new,rep,old=old,maybe=True)
    edge=lambda P,z=4,h=11,m="timber_grey":[M.beam((*a,z),(*b,z),6,h,m) for a,b in zip(P,P[1:])]
    def boards(a,b,h=(12,28,44),side=0):
        """three white boards on red posts, from a to b (points on the walking surface)"""
        L=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5; n=max(1,round(L/92))
        for k in range(n+1): x,y,z=(a[j]+(b[j]-a[j])*k/n for j in range(3)); M.beam((x,y,z-22),(x,y,z+50),5,5,red)
        for q in h: M.beam((a[0],a[1],a[2]+q),(b[0],b[1],b[2]+q),8,8,w)
    # ======== garden walk beside the yard building (35:25 to 35:54) ========
    M.remove(*[i for i in(*range(5409,5421),5489,5490) if i in E])
    wall(M,-668,15,1376,0,4,166,{1:"wall_bay_166_ribbed"},"y"); wall(M,357,1212,1376,0,5,166,{2:"wall_bay_166_ribbed"},"y"); wall(M,18,352,1622,0,2,166,{},"y")
    for i,m in((5488,cr),(5492,red),(5421,cr),(5435,red)): [M.paint(i,m,160,normal=n,maybe=True) for n in((1,0,0),)+(((0,1,0),(0,-1,0)) if i in(5488,5492) else ())]
    M.paint(5493,"roof_yellow",64,old="yellow",maybe=True); [M.paint(5493,red,128,normal=n,old="woodsiding",maybe=True) for n in((1,0,0),)]; M.paint(5493,cr,160,old="woodsiding",maybe=True)
    repaint([5407],("dirt_ground","woodchip",80),("carpet001","woodchip",80),("plywood","timber_grey",64))
    M.box((1862,-588,-4),(2036,1400,.6),pv,256); M.slab([(1780,1312),(1958,1400),(1958,1470),(1660,1470)],-4,.8,G,256); M.slab([(1560,1216),(1862,1216),(1862,1330),(1700,1330),(1560,1348)],-4,.5,pv,256)
    for n,x,y,r in(("plant_flax_big",1790,760,0),("plant_flax_big",1600,640,70),("plant_flax_big",1760,60,140),("plant_flax_big",1560,-220,200),("shrub_green",1720,470,0),("shrub_green",1570,900,60),("shrub_green",1780,-40,120),("bush_clipped",1770,-160,0),("bush_clipped",1716,-262,50),("bush_clipped",1530,460,90),
        ("plant_tussock",1826,850,0),("plant_tussock",1812,330,60),("plant_tussock",1700,-560,120),("plant_grass_gold",1800,1080,0),("plant_grass_gold",1640,-20,40),("boulder_big",1800,560,0),("boulder_big",1806,-330,110),("boulder",1826,-60,40),("tree_light",1690,1010,30),("tree_light",1770,400,160),("tree_young",1600,-390,0)): M.prop(n,(x,y,5),r)
    M.prop("bin_blue",(1840,660,6),0)
    # east end of the yard building's corridor: glazed doors, red posts, dark flax in front of the gable
    M.prop("library_doors",(1378,1280,32),0); M.box((1440,1212,150),(1520,1352,155),"corrugated_grey",64)
    for y in(1222,1342): M.box((1508,y-3,0),(1514,y+3,150),red); M.beam((1438,y,146),(1520,y,146),5,9,red)
    M.beam((1517,1212,146),(1517,1352,146),5,9,red)
    M.box((1380,1362,-4),(1520,1690,5),"woodchip",80); edge([(1380,1362),(1520,1362),(1520,1690),(1380,1690)])
    for k in range(5): M.prop("plant_flax",(1486,1396+k*64,4),k*60)
    for k in range(4): M.prop("shrub_green",(1436,1424+k*76,4),k*80)
    # ======== canteen: the white corner room, its verandah and the glass screen (40:45 to 41:48, 43:59) ========
    R=[i for i in area(-900,-530,-3210,-2675,-10,140) if i<9332]; repaint(R,("pwood1",cr,160),("hr_dust_blend",cr,160),("hr_conc_d2",cr,160),("hr_metal_panel_002",w,64),("vertigo_concretefloorc",c,192)); repaint([1543],("vertigo_concretefloorc",c,192))
    for a,b in(((-912,-3212,120),(-906,-2664,138)),): M.box(a,b,red)
    for a,b in(((-906,-2670,120.3),(-545,-2664.3,137.7)),((-906,-3211.7,120.3),(-545,-3206,137.7))): M.box(a,b,w)
    M.box((-905.5,-3205.5,132.5),(-545.5,-2670.5,137),"corrugated_grey",64)
    for k in range(9): y=-3176+k*60; M.beam((-906,y,119),(-728,y,119),4,8,w)
    for y in(-3190,-3030,-2860): M.box((-889,y-3,0),(-883,y+3,116),g)
    M.beam((-886,-3204,113),(-886,-2684,113),5,6,w)
    M.box((-708,-2681,4),(-664,-2677.5,100),w); M.box((-702,-2677.5,52),(-670,-2676.8,92),"window_glass",64); M.box((-712,-2676,-4),(-656,-2640,10),c,128)      # side door and its step
    M.resize(2938,(-1184,-2424,-8),(178,-1984,0))                               # this ground overlapped its neighbour by 12 units
    # note 124: ONE long even ramp from past the verandah posts to a short landing at the corridor door (41:48, 43:59). The user's short ramp and its rails stood at the end of mine: two ramps in a row
    M.remove(1543,1544,1546,1547,1548)
    x0,x1,x2,y0,y1=-1130,-612,-544,-3328,-3201; up=lambda x:32*(x-x0)/(x1-x0); M.poly([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),(x1,y0,32),(x1,y1,32)],[[0,3,2,1],[0,4,5,3],[1,2,5,4],[0,1,4],[3,5,2]],[c]*5,192); M.box((x1,y0,-8),(x2,y1,32),c,192)
    def rail(y,a,b,n):
        for k in range(n): x=a+4+(b-a-8)*k/(n-1); z=up(min(x,x1)); M.beam((x,y,z),(x,y,z+46),2.6,2.6,g)
        for q,r in((a,min(b,x1)),(x1,b)):
            if r>q: M.beam((q,y,up(q)+4),(r,y,up(min(r,x1))+4),4,9,w); [M.beam((q,y,up(q)+h),(r,y,up(min(r,x1))+h),2.8,2.8,m) for h,m in((26,g),(46,w))]
    rail(y0+3,x0,x2-4,8); rail(y1-3,x0,-892,4)                                  # yard side open only up to the canteen's corner; from there a handrail on its wall
    M.beam((-886,y1-3,up(-886)+36),(x1,y1-3,68),2.4,2.4,g); M.beam((x1,y1-3,68),(x2-6,y1-3,68),2.4,2.4,g); [M.box((x-1,y1-3,up(min(x,x1))+33),(x+1,y1+1,up(min(x,x1))+36),g) for x in(-860,-740,-620,-570)]
    # ======== lawn and woodchip yard (41:59 to 43:55) ========
    M.remove(*[i for i in(2279,2280) if i in E])
    M.slab([(-1900,-4900),(-1500,-4900),(-1500,-4350),(-930,-4350),(-1085,-3335),(-1500,-3250),(-1900,-3450)],-4,.8,G,256)
    M.slab([(-1085,-3332),(-930,-4350),(-544,-4350),(-544,-3332)],-4,1.8,"woodchip",80); M.box((-930,-5216,-4),(-544,-4350,1.8),"woodchip",80); edge([(-1088,-3332),(-934,-4346)],3,8)
    for n,x,y,r in(("tree_light",-756,-3930,0),("tree_light",-762,-4560,100),("tree_light",-900,-3700,200),("tree_young",-720,-3560,40),("shrub_green",-690,-4040,0),("plant_grass_gold",-640,-3400,0),("plant_grass_gold",-720,-3410,80),("groundcover_green",-850,-5060,0),("groundcover_green",-860,-4960,120),("shrub_green",-628,-4700,60)): M.prop(n,(x,y,1),r)
    # covered link between the two buildings, in line with the front corridor
    X0,X1,Y0,Y1=-930,-544,-5344,-5216; M.box((X0,Y0,-4),(X1,Y1,32),c,192); M.box((X0,Y0-8,142),(X1,Y1+8,148),cr,160)
    for y,s in((Y0+3,-1),(Y1-3,1)):
        M.beam((X0,y,140),(X1,y,140),6,12,red); M.box((X0,y+s*9-2,140),(X1,y+s*9+2,154),red)
        for k in range(5): x=X0+5+(X1-X0-10)*k/4; M.box((x-3,y-3,32),(x+3,y+3,136),red)
        for z in(44,76): M.beam((X0,y,z),(X1,y,z),4,9,w)
    # ======== classroom beside the car park: red posts, gable with the glass entry booth, boarded ramp (42:03 to 43:21) ========
    x0,x1,y0,y1=-1500,-930,-5700,-4350; M.box((x0+6,y0+6,-4),(x1-6,y1-6,30),red,128); M.box((x0,y0,30),(x1,y1,176),cr,160); m=(x0+x1)/2
    v=[(x,y,z) for y in(y0-6,y1+6) for x,z in((x0-16,176),(x1+16,176),(x1+16,188),(m,252),(x0-16,188))]; f=[[0,1,2,3,4],[9,8,7,6,5]]+[[(k+1)%5,k,5+k,5+(k+1)%5] for k in range(5)]; mt=[cr,cr,cr,red,"cream_ribbed","cream_ribbed",red]
    try: M.poly(v,f,mt,64)
    except AssertionError: M.poly(v,[q[::-1] for q in f],mt,64)
    P,H="wall_bay_166_plain","wall_bay_166_a"; wall(M,y0,y1,x1,0,8,166,{2:H,4:P,5:"wall_bay_166_ribbed",6:P,7:P},"y"); wall(M,y0,y1,x0,180,8,166,{},"y")
    for y,s in((y1,1),(y0,-1)):
        for k in range(1,6): x=x0+(x1-x0)*k/6; M.box((x-1.6,min(y,y+s*2),30),(x+1.6,max(y,y+s*2),178),cr,160)
        M.box((x0,min(y,y+s*1.6),102),(x1,max(y,y+s*1.6),104.5),cr,160)
        for x in(x0-3,x1-5): M.box((x,min(y,y+s*3.2),0),(x+8,max(y,y+s*3.2),177.5),red)
    bx,by=-1240,y1; M.box((bx-34,by,-4),(bx+34,by+48,32),"concrete_block",64); M.box((bx-36,by,134),(bx+36,by+51,139),w); M.box((bx+30,by,32),(bx+34,by+44,134),cr,160)
    for x in(bx-34,bx-2,bx+30): M.box((x,by+44,32),(x+4,by+48,134),w)
    for z in(32,80,130): M.box((bx-34,by+44.5,z),(bx+30,by+47.5,z+4),w)
    for z0,z1 in((36,80),(84,130)):
        for x in(bx-30,bx+2): M.box((x,by+45.6,z0),(x+28,by+46.4,z1),"glass_pale",64)
    M.box((bx-30,by-1,32),(bx+24,by+2,130),w); M.box((bx-22,by+2,78),(bx+16,by+2.8,122),"window_glass",64)
    L=bx-120; M.box((L,by+2,20),(bx-34,by+92,32),c,128); M.poly([(L-420,by+2,0),(L,by+2,0),(L,by+92,0),(L-420,by+92,0),(L,by+2,32),(L,by+92,32)],[[0,3,2,1],[0,4,5,3],[1,2,5,4],[0,1,4],[3,5,2]],[c]*5,192)
    boards((L-420,by+90,0),(L,by+90,32)); boards((L,by+90,32),(bx-38,by+90,32)); boards((L-420,by+6,0),(L-150,by+6,20.6))
    # ======== white building across the yard with its porch screen and bushes (40:35) ========
    R=[i for i in area(-1925,-1180,-2490,-1395,-10,156) if i<9332]; repaint(R,("woodsiding",cr,160),("hr_dust_blend",w,128),("pwood1",w,64))
    for y0,y1 in((-2484,-2394),(-2390,-2304)):
        M.box((-1582,y0,4),(-1578,y1,62),"timber_grey",64); M.box((-1581,y0,66),(-1579,y1,124),"glass_pale",64)
        for z in(2,62,122): M.box((-1584,y0,z),(-1576,y1,z+4),w)
        for y in(y0,y1-4): M.box((-1584,y,0),(-1576,y+4,126),w)
    M.box((-1570,-2410,-4),(-1190,-2306,5),"woodchip",80); edge([(-1570,-2306),(-1570,-2410),(-1190,-2410),(-1190,-2306)])
    for n,x,y,r in(("bush_clipped",-1500,-2356,0),("bush_clipped",-1404,-2352,70),("bush_clipped",-1270,-2356,20),("plant_grass_gold",-1546,-2386,0),("plant_grass_gold",-1448,-2388,60),("plant_grass_gold",-1340,-2382,120),("plant_grass_gold",-1222,-2384,200),("plant_tussock",-1320,-2340,0)): M.prop(n,(x,y,4),r)
    # ======== long sheds along the field: the fence outlines were their footprints ========
    def shed(x0,x1,y0,y1,h,ridge,roof,n):
        M.box((x0-3,y0-3,-4),(x1+3,y1+3,h),cr,160); m=(x0+x1)/2; v=[(x,y,z) for y in(y0-10,y1+10) for x,z in((x0-16,h),(x1+16,h),(m,ridge))]; f=[[0,1,2],[5,4,3],[1,0,3,4],[2,1,4,5],[0,2,5,3]]; mt=[cr,cr,w,roof,roof]
        try: M.poly(v,f,mt,64)
        except AssertionError: M.poly(v,[q[::-1] for q in f],mt,64)
        for k in range(n):
            y=y0+(y1-y0)*(k+.5)/n; M.box((x1+2,y-46,66),(x1+5,y+46,118),w)
            for a in(-42,2): M.box((x1+4,y+a,70),(x1+5.8,y+a+40,114),"window_glass",64)
    shed(-2912,-2460,-3396,-2640,150,206,"corrugated_grey",4); shed(-2912,-2460,-2552,-2116,150,206,"corrugated_grey",2)
    M.box((-2302,-3384,-4),(-2290,-2330,44),"concrete_block",64); repaint([1873,1874],("miscwood","concrete_agg",128),("dirt_ground","woodchip",80))
