"""Area 7: the front. Path and ramp to the covered walkway, front buildings' outsides, lawn and trees, driveway, car park edge, street."""
import math; from school_03_north import wall, rail
def build(M):
    E=M.ids; c,pv,w,red,cr,G,A="concrete_agg","paving_dark","white_paint","painted_red","cream_panel","grass_lawn","asphalt"
    S,NR=-10400,-5996                                                            # new south edge of the map; old one
    M.resize(2,(-10768,S,-80),(5796,12364,1536))                                 # sky box: further south for the street, higher for the trees and the flue
    # ---- ground ----
    M.box((-10768,-7840,-8),(5796,NR,0),A,256); M.box((1435,NR,-8),(5796,-5800,0),A,256); M.box((5380,-5800,-8),(5796,-1848,0),A,256)
    M.box((-10768,-7000,-4),(-2912,-4496,.6),G,256)
    P=[(1560,-6960),(1664,-6960),(1800,-5640),(1700,-5640)]                     # path from the street to the front path
    M.slab(P,-4,.9,pv,256); M.slab([(1700,-5640),(2470,-5640),(2470,-5552),(1560,-5552),(1560,-5640)],-4,.9,pv,256)
    M.slab([(-1900,-6960),(1560,-6960),(1676,-5862),(-1900,-5862)],-4,.8,G,256); M.slab([(1664,-6960),(1830,-6960),(1960,-6560),(2410,-5640),(1800,-5640)],-4,.8,G,256)
    M.slab([(2380,-6960),(4860,-6960),(4700,-6560),(2560,-6560)],-4,.8,G,256); [M.beam((*a,3),(*b,3),9,10,c) for a,b in(((2380,-6960),(2560,-6560)),((2560,-6560),(4700,-6560)),((4700,-6560),(4860,-6960)))]
    M.box((-544,-5862,-4),(1440,-5730,5),"woodchip",80)
    for k in range(5): x=-540+k*396; M.beam((x,-5866,6),(x+390,-5866,6),13,13,"timber_grey")
    # ---- front buildings: outside walls and roofs ----
    wall(M,-5216,-3328,1376,0,12,151,{0:"wall_bay_151_half_l",3:"wall_bay_151_half_r",4:"wall_bay_151_ribbed",5:"wall_bay_151_ribbed",6:"wall_bay_151_half_l",7:"wall_bay_151_ribbed",8:"wall_bay_151_ribbed",9:"wall_bay_151_half_l"},"y")
    wall(M,-5728,-5344,1376,0,2,151,{},"y"); wall(M,-544,1376,-5728,270,12,151,{0:"wall_bay_151_ribbed",1:"wall_bay_151_half_l",3:"wall_bay_151_ribbed",5:"wall_bay_151_half_r",7:"wall_bay_151_ribbed",8:"wall_bay_151_ribbed",10:"wall_bay_porch"})
    wall(M,-5216,-3328,-544,180,12,151,{3:"wall_bay_151_ribbed",8:"wall_bay_151_ribbed"},"y"); wall(M,-5728,-5344,-544,180,2,151,{},"y"); wall(M,2016,3936,-3712,270,12,151,{3:"wall_bay_151_ribbed",8:"wall_bay_151_ribbed"})
    for i,ns in((1254,((1,0,0),)),(1253,((1,0,0),(-1,0,0),(0,-1,0))),(1255,((-1,0,0),)),(911,((-1,0,0),(1,0,0),(0,-1,0))),(912,((1,0,0),))):
        for n in ns: M.paint(i,cr,160,normal=n,maybe=True)
    # the video shows no eaves on the building beside the cabbage trees (49:46, 49:54), nor along the path side of the long front wing (46:04, 49:41)
    for i,ax,old,new in((916,0,1952,2016),(916,0,4000,3936),(916,1,-3800,-3712),(1232,0,1952,2016),(1233,0,1952,2016),(1234,0,4000,3936),(1237,0,4000,3936),(1542,0,1807,1824),(1542,1,-2896,-2806),(1542,1,-2160,-2282),(1406,0,1440,1394),(1413,0,1440,1394)): M.slide(i,ax,old,new)
    for i in(1233,1234,1237,1542): M.paint(i,"cream_ribbed",64,old="italy_roof",maybe=True); M.paint(i,cr,160,old="inferno_shop",maybe=True)
    for i in(1406,1407,1413,1585,916,1232):
        if i in E: M.paint(i,"cream_ribbed",64,old="italy_roof",maybe=True); [M.paint(i,red if i not in(916,1232) and abs(n[1 if i in(1413,1585) else 0]) else cr,160,normal=n,old="inferno_shop",maybe=True) for n in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))]; M.paint(i,cr,160,old="inferno_shop",maybe=True)
    for a,b in(((1391,-5160,168),(1397,-3332,186)),((-608,-5819,168),(1394,-5813,186)),((1391,-5816,168),(1397,-5160,186)),((-611,-5816,168),(-605,-3328,186))): M.box(a,b,red)
    for y in(-3600,-3470): M.box((2013,y-24,84),(2017,y+24,128),w); M.box((2012,y-20,88),(2016,y+20,124),"window_glass",64)   # small windows in the gable beside the cabbage trees
    M.box((1998,-3680,62),(2015,-3636,98),w); M.beam((1997.5,-3658,80),(1999,-3658,80),26,26,"dark_metal")                      # heat pump
    for i in(4523,): M.paint(i,"siding",64,normal=(-1,0,0),maybe=True)
    for i in(4740,4742,4744,4745,4883,4884,4887,4888,4889,4890,4891,4892): 
        if i in E: [M.paint(i,"siding",64,normal=n,maybe=True) for n in(((0,-1,0),) if i not in(4740,4744) else ((1,0,0),(-1,0,0)))]
    M.paint(4905,"cream_ribbed",64,old="italy_roof",maybe=True); M.paint(4905,w,128,old="inferno_shop",maybe=True)
    # ---- steps at the end of the front corridor ----
    for k in range(3): M.box((1376,-5338,21-10.6*k),(1410+26*k,-5222,24-10.6*k),"galvanised",64); [M.box((1376,y-2,0),(1408+26*k,y+2,21-10.6*k),red) for y in(-5326,-5234)]
    for y in(-5340,-5220): rail(M,(1384,y,30),(1462,y,4),red,78)
    # ---- long garden bed against the east wall ----
    x0,x1,y0,y1=1390,1560,-5196,-3330; M.box((x0,y0,-4),(x1,y1,5),"woodchip",80); [M.beam((*a,3),(*b,3),6,11,"timber_grey") for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,-3790)))]
    for k,(x,y) in enumerate(((1462,-5060),(1462,-4840),(1480,-4700),(1462,-4500),(1476,-4330),(1462,-4180),(1480,-4040),(1464,-3960),(1462,-3580),(1462,-3430))): M.prop("plant_flax_big",(x,y,2),k*70)
    for x,y,r in((1500,-5140,0),(1532,-5090,100)): M.prop("boulder_big",(x,y,0),r)
    for x,y,r in((1500,-4940,0),(1504,-4600,70),(1496,-4240,140),(1426,-4400,30)): M.prop("plant_tussock",(x,y,4),r)
    for x,y,r in((1506,-3700,0),(1500,-3630,80),(1508,-3560,190),(1504,-3490,250)): M.prop("shrub_yellow",(x,y,4),r)
    M.prop("hose_cabinet",(1404,-3870,4),0)
    # ---- paved front path, ramp and steps up to the covered walkway ----
    M.box((1564,-5552,-4),(1948,-3332,.7),pv,256); [M.beam((1564,y,.6),(1948,y,.6),1.6,.8,"dark_metal") for y in range(-5400,-3800,200)]; M.beam((1746,-5552,.6),(1746,-3790,.6),1.6,.8,"dark_metal")
    ya,yb=-3780,-3390; M.poly([(1572,ya,0),(1738,ya,0),(1738,yb,0),(1572,yb,0),(1572,yb,32),(1738,yb,32)],[[0,3,2,1],[0,1,5,4],[2,3,4,5],[0,4,3],[1,2,5]],[A,pv,c,c,c],256); M.box((1572,yb,-2),(1738,-3328,32),c,192)
    M.box((1738,ya-6,-4),(1750,-3328,44),c,128); M.poly([(1560,ya-6,-2),(1572,ya-6,-2),(1572,-3328,-2),(1560,-3328,-2),(1560,ya-6,10),(1572,ya-6,10),(1572,-3328,42),(1560,-3328,42)],[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[c]*6,128)
    for k in range(6): y=ya+6+k*(yb-ya+30)/5; z=8+32*k/5; M.beam((1556,y,0),(1556,y,z+34),5,5,red)
    M.beam((1556,ya-4,44),(1556,-3350,76),5,8,w)
    for k in range(3): M.box((1750,-3328-14*(3-k),-2),(1892,-3328,8*(k+1)),c,128)
    Q=[(1892,-3330),(1896,-3450),(1912,-3580),(1938,-3700),(1966,-3800)]          # curved retaining wall of the cabbage tree garden
    for a,b in zip(Q,Q[1:]): M.beam((*a,18),(*b,18),12,44,c,128)
    M.remove(*[i for i in(1540,4524) if i in E]); M.slab(Q+[(2010,-3800),(2010,-3330)],-4,24,"woodchip",80)
    for x,y,r in((1942,-3482,0),(1944,-3572,130),(1950,-3656,240)): M.prop("tree_cabbage_tall",(x,y,22),r)
    for x,y,r in((1960,-3440,0),(1970,-3600,80),(1972,-3740,150)): M.prop("plant_flax",(x,y,22),r)
    # ---- flat white canopy over the walkway, red posts, three-board rails ----
    X0,X1,Y0,Y1=1398,2016,-3400,-3186; M.box((X0,Y0+4,155),(X1,Y1-4,166),cr,160)
    for y in(Y0,Y1-5): M.box((X0,y,151),(X1,y+5,171),w)
    for y in(-3344,-3192):
        M.beam((X0,y,150),(X1,y,150),5,10,red)
        for x in(1566,1744,1890): M.box((x-3,y-3,0 if y<-3340 else 32),(x+3,y+3,146),red)
    for a,b in((1384,1556),(1896,2012)):
        for x in(a+4,(a+b)/2,b-4): M.box((x-2.5,-3336,20),(x+2.5,-3331,76),red)
        for z in(42,57,72): M.box((a,-3339,z-4),(b,-3336,z+4),w)
    # ---- drinking trough and garden at the end of the path ----
    M.box((1650,-5466,-4),(1740,-5444,28),"concrete_block",64); M.box((1647,-5470,28),(1743,-5440,36),"galvanised",64); M.box((1647,-5443,17),(1743,-5440,28),"galvanised",64); M.box((1743,-5450,-4),(1944,-5442,7),c,128); M.box((1566,-5450,-4),(1647,-5442,7),c,128)
    M.box((1566,-5548,-4),(1944,-5450,5),"woodchip",80); [M.prop("shrub_green",(x,y,0),r) for x,y,r in((1610,-5500,0),(1880,-5490,70))]; [M.prop("shrub_yellow",(x,y,3),r) for x,y,r in((1700,-5510,10),(1800,-5500,130))]
    # ---- diagonal-board fence along the front of the building, with the gap beside the ivy hedge (Street View, 48:50, 49:24) ----
    FY=-5880; M.box((480,FY-30,-4),(1690,-5862,2.2),"woodchip",80); M.box((1440,-5862,-4),(1692,-5640,2),"woodchip",80); M.box((1440,-5640,-4),(1560,-5230,2),"woodchip",80)
    def boards(a,b):
        n=max(1,round((b-a)/112)); M.beam((a,FY,68),(b,FY,68),7,4,"timber_brown")          # sill height and faded, as Street View shows it from the road (2026-12-18); it was 112 high
        for k in range(n): x,q=a+(b-a)*k/n,a+(b-a)*(k+1)/n; M.box((x+3,FY-2,4),(q-3,FY+2,66),"boards_weathered",64)
        for k in range(n+1): x=a+(b-a)*k/n; M.box((x-4,FY-4,-2),(x+4,FY+4,71),"timber_brown")
    boards(494,668); boards(770,1478)
    for k in range(3): M.prop("hedge_ivy",(420-126*k,FY+4,0),90)
    M.prop("hedge_ivy",(560,FY+36,0),90)
    for n,x,y,r in(("shrub_green",612,FY-46,0),("shrub_green",930,FY-58,60),("bush_clipped",1130,FY-48,20),("bush_clipped",190,FY-150,0),("plant_tussock",1530,FY+10,0),("plant_tussock",1590,FY+40,70),("plant_grass_gold",1500,FY+60,120)): M.prop(n,(x,y,1),r)
    for k in range(7): M.box((716+(k%2)*8,FY-40+k*20 if k<3 else -5820,0),(768+(k%2)*8,FY-24+k*20 if k<3 else -5800,3.2),c,96) if k<3 else M.box((790+110*(k-3),-5826+(k%2)*12,0),(862+110*(k-3),-5792+(k%2)*12,6.2),c,96)
    M.box((1330,-6200,-4),(1650,-6016,4),"woodchip",80); [M.beam((*a,6),(*b,6),13,13,"timber_grey") for a,b in(((1330,-6206),(1656,-6206)),((1656,-6200),(1672,-6016)))]; [M.prop("plant_tussock",(x,y,3),r) for x,y,r in((1400,-6120,0),(1520,-6070,90))]
    # ---- trees, traced from the photo ----
    for n,x,y,r,*k in(("tree_big",-1620,-6250,0,1.25),("tree_big",-1050,-6560,70,1.3),("tree_big",-430,-6230,140,1.3),("tree_big",-560,-6800,200,1.2),("tree_big",-810,-6300,300,1.2),("tree_big",-150,-6590,250,1.25),("tree_light",350,-6620,30,1.2),("tree_light",880,-6240,100,1.15),("tree_light",1590,-6150,260,1.15),("tree_light",1240,-6640,60,1.1),("tree_birch",1705,-5905,0),("tree_birch",1835,-5850,80),("tree_birch",1985,-5900,170),("tree_birch",2120,-5830,250),("tree_birch",2300,-5790,40),("tree_conifer",330,-6010,0),
        ("tree_light",2700,-6740,10,1.3),("tree_light",3010,-6690,80,1.2),("tree_redwood_old",3260,-6830,0,1.45),("tree_light",3610,-6800,200,1.3),("tree_sapling",4080,-6860,0),("tree_sapling",4330,-6850,90),("tree_sapling",4600,-6860,180),("tree_maple",4660,-3560,40),("tree_maple",-1280,-3880,0),("tree_maple",-1640,-3960,120),("tree_conifer",4120,-3300,50)): M.prop(n,(x,y,0),r)["scales"]=(k[0] if k else 1.,)*3      # sizes from Street View (2026-12-18): three to four times the buildings in the eastern clump only (two more there); west of it and by the west car park slim trees about twice the buildings (all four Street View dates, 2026-12-19); the redwood tallest, bare below by 2023
    # ---- gardens in front of the office and classrooms ----
    for a,b,d,e in((1960,2780,-5190,-5030),(3200,4440,-5010,-4868)):
        M.box((a,d,-4),(b,e,5),"woodchip",80); [M.beam((*p,5),(*q,5),6,12,"timber_grey") for p,q in(((a,d),(b,d)),((a,d),(a,e)),((b,d),(b,e)))]
        for k in range(int((b-a)/150)): M.prop(("shrub_green","plant_flax","shrub_yellow","plant_tussock","bush_clipped")[k%5],(a+80+k*150,(d+e)/2+14*(-1)**k,4),k*55)
    # ---- driveway: angle parks ----
    for k in range(8): x=2960+232*k; M.beam((x,-5640,4),(x+96,-5664,4),11,9,"plastic_dark")          # black wheel stops
    # ---- car park on the west side ----
    for k in range(19): y=-6700+176*k; M.beam((-2400,y,.5),(-2060,y,.5),5,1.2,w)
    M.box((-1960,-6960,-4),(-1900,-3640,1),G,256)
    # ---- low fence along the street, chicane at the path ----
    F=-6972
    def fence(a,b):
        n=round((b-a)/118)
        for k in range(n+1): x=a+(b-a)*k/n; M.box((x-4,F-4,-2),(x+4,F+4,46),red)
        M.beam((a-6,F,44),(b+6,F,44),5,6,w)
    fence(-1850,1480); fence(2420,4780)
    # two overlapping white tube gates across the path (Street View): one from the end of the fence, one from a post nearer the street; you walk round both
    M.prop("gate_white",(1480,F,0),-90)["scales"]=(.7,.7,.8); M.prop("gate_white",(1700,F-64,0),90)["scales"]=(.7,.7,.8); M.box((1696,F-4,-2),(1704,F+4,46),red)
    # ---- street ----
    K=-7170; M.box((-10768,K+8,-4),(-2600,-7000,1.2),A,256)
    for a,b in((-10768,-2860),(-2380,1790),(2400,4880),(5440,5796)): M.box((a,K-5,-4),(b,K+5,5),c,128); M.box((a,-7010,-4),(b,-6985,1),G,256)
    for k in range(34): x=-7600+400*k; M.box((x,-7494,-3),(x+170,-7486,.6),"paint_worn",48)
    [M.box((x,-7276,-3),(x+70,-7270,.6),"plastic_yellow") for x in range(2440,5700,150)]                 # no-stopping dashes west of the west driveway; the far side of the street is in school_20_street.py
    M.prop("bus_stop",(-1690,K+22,0),0); M.prop("sign_parking",(1530,K+22,0),0); [M.prop("sign_small",(x,F-16,0),270) for x in(610,900,1190,1420)]
    # ---- east boundary hedge, neighbours west of the car park ----
    [M.prop("hedge_long",(5738,-6810+k*378,0),0 if k%2 else 180) for k in range(26)]      # boundary hedge along the driveway (aerial)
    for k in range(6): M.prop("tree_conifer",(5560,-6500+820*k,0),k*70)
    def house(x0,x1,y0,y1,wm,rm,pk=250):
        M.box((x0,y0,-4),(x1,y1,130),wm,64); m=(y0+y1)/2; v=[(x,y,z) for x in(x0-20,x1+20) for y,z in((y0-24,128),(y1+24,128),(m,pk))]; f=[[2,1,0],[3,4,5],[0,1,4,3],[1,2,5,4],[2,0,3,5]]
        try: M.poly(v,f,[wm,wm,w,rm,rm],64)
        except AssertionError: M.poly(v,[q[::-1] for q in f],[wm,wm,w,rm,rm],64)
        for x in(x0+90,x1-170): M.box((x,y0-2,50),(x+90,y0+1,108),"window_glass",96)
        for y in(y0+60,y1-150): M.box((x1-1,y,50),(x1+2,y+90,108),"window_glass",96)
    # the neighbour east of the entrance: an A-frame, its roof down to the ground, a balcony in the street gable (Street View 2008 to 2023)
    x0,x1,y0,y1,pk=-4200,-3840,-6210,-5640,335; xm=(x0+x1)/2; v=[(x,y,z) for y in(y0,y1) for x,z in((x0,6),(x1,6),(xm,pk))]; f=[[0,1,2],[5,4,3],[0,3,4,1],[1,4,5,2],[2,5,3,0]]; mt=["timber_brown","timber_brown","concrete_agg","roof_slate","roof_slate"]
    try: M.poly(v,f,mt,64)
    except AssertionError: M.poly(v,[q[::-1] for q in f],mt,64)
    M.box((xm-82,y0-34,150),(xm+82,y0,155),"timber_brown",64); [M.box((x-2,y0-34,155),(x+2,y0-30,190),w,64) for x in range(int(xm)-80,int(xm)+81,32)]; M.box((xm-82,y0-34,188),(xm+82,y0-30,192),w,64)
    M.box((xm-40,y0-1.5,160),(xm+40,y0+1,236),"window_glass",96); M.box((xm-58,y0-1.5,30),(xm-8,y0+1,120),"window_glass",96); house(-6150,-5650,-6500,-5500,"cream_panel","corrugated_grey")
    for k,(x,y) in enumerate(((-3250,-4760),(-3300,-5300),(-3240,-5900),(-3300,-6450),(-4900,-5000),(-5000,-6300),(-4300,-4800),(-6700,-5200),(-6800,-6400),(-5700,-4800))): M.prop(("tree_conifer","tree_big","tree_light")[k%3],(x,y,0),k*47)
