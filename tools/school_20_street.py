"""The street as Street View shows it (July 2023; 32 pairs compared on 2026-12-18, list in reference/street8_findings.md).
North is -y, east is -x. The far (north) side: a kerb, a grass verge, a bank down to a drain and a rough, wet paddock, lower than the road, open to a far tree line.
Only north-east of the entrance is there a new paling fence with roofs behind it, bare ground, a new footpath and steel street lights. Slim trees and scrub on the verge,
power poles with wires from opposite the lawn westwards. Also: the ends of the road, the neighbour east of the entrance, parked cars, road patches, the trees on the west boundary."""
import math, random
N0,S,X0,X1,D,XT=-7840,-10400,-10768,5796,-22,-2880       # north edge of the seal, north edge of the map, east and west edges, paddock level, where the low ground starts
def gz(y): return 1 if y>=-7900 else 1-41*(-7900-y)/100 if y>=-8000 else -40 if y>=-8030 else -40+18*(-8030-y)/80 if y>=-8110 else D     # ground height west of XT
def build(M):
    r=random.Random(20); c,w,G,RG,dk="concrete_agg","white_paint","grass_lawn","grass_rough","leaf_dark"
    def P(n,x,y,z=0,yaw=0,k=1.,**kw): M.prop(n,(x,y,z),yaw,**kw)["scales"]=(k,k,k)
    def extrude(sec,a0,a1,axis,mat,rep=256):
        """a solid with the cross-section sec [(h,z)...] pushed from a0 to a1 along x (axis 0, h is y) or y (axis 1, h is x)"""
        v=[((a,h,z) if axis==0 else (h,a,z)) for a in(a0,a1) for h,z in sec]; k=len(sec); f=[list(range(k)),list(range(2*k-1,k-1,-1))]+[[(i+1)%k,i,k+i,k+(i+1)%k] for i in range(k)]
        try: M.poly(v,f,[mat]*len(f),rep)
        except AssertionError: M.poly(v,[q[::-1] for q in f],[mat]*len(f),rep)
    # ---- ground north of the road ----
    M.box((X0,S,-80),(-3000,N0-40,1),RG,256); M.box((X0,N0-40,-80),(-2900,N0+30,.9),"gravel",128)                      # east: level ground, gravel shoulder
    M.box((-3000,-7900,-80),(X1,N0-10,1),RG,256); M.box((-2900,N0-10,-80),(X1,N0,5),c,128)                            # verge and kerb
    extrude([(-3000,-80),(-3000,1),(XT,D),(XT,-80)],S,-7900,1,RG)                                                   # the ground drops westwards
    M.box((XT-12,-8012,-80),(XT+4,-7896,5),c,128); M.beam((XT+4,-8000,-30),(XT+10,-8000,-30),30,30,"dark_metal")       # culvert head where the drain starts
    extrude([(-7900,-80),(-7900,1),(-8000,-40),(-8000,-80)],XT,X1,0,RG); M.box((XT,-8030,-80),(X1,-8000,-40),RG,256)
    extrude([(-8030,-80),(-8030,-40),(-8110,D),(-8110,-80)],XT,X1,0,RG); M.box((XT,S,-80),(X1,-8110,D),RG,256)
    for a,b in((-2700,-1500),(-600,900),(2100,3400),(4300,5500)): M.box((a,-8027,-40),(b,-8003,-38.6),"water_still",256)   # water lying in the drain
    for Q in([(-300,-9150),(200,-9050),(800,-9120),(1100,-9350),(900,-9600),(300,-9700),(-250,-9550),(-450,-9350)],[(-1900,-8800),(-1500,-8740),(-1200,-8850),(-1350,-9000),(-1800,-9010)],
             [(-450,-9390),(-450,-9330),(-900,-9120),(-930,-9180)],[(-930,-9180),(-900,-9120),(-1230,-8880),(-1270,-8930)],[(-1900,-8900),(-1860,-8850),(-2260,-8570),(-2310,-8610)],[(-2310,-8610),(-2260,-8570),(-2460,-8200),(-2520,-8220)],[(-2520,-8220),(-2460,-8200),(-2530,-8105),(-2590,-8105)]):
        M.slab(Q,D+.3,D+1.7,"water_still",256)                                                                          # ponds and the winding drain between them
    # ---- north-east of the entrance: bare ground, pipes, paling fence with roofs behind, footpath, street lights, young trees ----
    FY=-8520; M.slab([(-4250,-7930),(-3700,-7905),(-3120,-7960),(-3020,-8200),(-3060,FY+6),(-4100,FY+6),(-4330,-8250)],-4,1.5,"dirt",128)
    M.box((X0+8,FY-6,-4),(-3450,FY,94),"ply_honey",128); M.box((-3456,S,-4),(-3450,FY,94),"ply_honey",128); [M.box((x,FY,-4),(x+7,FY+4,96),"planks",64) for x in range(X0+60,-3460,260)]
    for z in(18,70): M.box((X0+8,FY,z),(-3450,FY+3,z+5),"planks",64)
    for k in range(9):
        x=-10300+k*760+r.uniform(-90,90); wd=r.uniform(420,600); M.box((x,-9100,-4),(x+wd,-8950,100),r.choice(("siding","cream_panel","concrete_agg")),128); v=[(q,y,z) for q in(x-14,x+wd+14) for y,z in((-9114,98),(-8936,98),(-9025,160))]; f=[[0,2,1],[3,4,5],[0,1,4,3],[1,2,5,4],[2,0,3,5]]; m=r.choice(("roof_slate","corrugated_grey","roof_slate"))
        try: M.poly(v,f,[m]*5,64)
        except AssertionError: M.poly(v,[q[::-1] for q in f],[m]*5,64)
    x=X0+8
    while x<-3460: n=min(-3456,x+r.uniform(380,820)); M.box((x,-9240,-4),(n,-9150,r.uniform(230,300)),dk,96); x=n      # trees behind the roofs: they hide the black band at the foot of the sky
    for x in(-3350,-3240): M.box((x,-8350,1),(x+96,-8230,4),"planks",64)
    for dy,z in((0,16),(30,16),(60,16),(90,16),(15,42),(45,42),(75,42),(30,68)):                                    # round drain pipes stacked by the end of the fence, dark inside
        ring=lambda q:[(-8340+dy+q*math.cos(t*math.pi/5),z+q*math.sin(t*math.pi/5)) for t in range(10)]; extrude(ring(14.5),-3380,-3130,0,c,64); extrude(ring(11.5),-3381,-3129,0,"plastic_dark",64)
    M.slab([(X0,-8010),(X0,-7950),(-4000,-7950),(-4090,-8010)],-4,2.2,c,128)                                           # the new footpath
    for x in(-3900,-6100,-8300): P("lamp_post",x,-7905,1,90,1.45)
    for k in range(7): P("tree_young",-4350-k*900+r.uniform(-60,60),-8090,1,r.uniform(0,360),r.uniform(.9,1.15))
    M.box((X0+6,FY,-4),(X0+96,-8100,240),dk,96)
    # ---- the verge west of there: slim trees, scrub, tussock; poles with wires; the planted kerb build-out opposite the west driveway ----
    for n,x,k in(("tree_light",-2650,1.5),("tree_young",-2250,1.2),("tree_light",-1650,1.5),("tree_light",150,1.6),("tree_young",420,1.1),("tree_light",2050,1.5),("tree_young",2380,1.3),("tree_young",3250,1.2),("tree_light",3850,1.5),("tree_light",4700,1.4),("tree_young",5400,1.2)):
        y=-7950+r.uniform(-25,15); P(n,x,y,gz(y)-2,r.uniform(0,360),k,bakelighting=0)
    for k in range(88):
        x=-2840+k*97+r.uniform(-40,40); y=r.uniform(-7990,-7895)
        if x<X1-60: P(r.choice(("plant_tussock","plant_tussock","plant_flax","plant_grass_gold","shrub_green","shrub_yellow","shrub_viburnum","plant_flax_big","plant_tussock")),x,y,gz(y)-1,r.uniform(0,360),r.uniform(.85,1.25))
    for k in range(46):
        x,y=r.uniform(-2750,5600),r.uniform(-9950,-8160)
        if not(-500<x<1150 and -9750<y<-9000) and not(-1950<x<-1150 and -9050<y<-8700): P(r.choice(("plant_tussock","plant_grass_gold","plant_tussock")),x,y,D-1,r.uniform(0,360),r.uniform(.9,1.4))
    X=(500,2720,5100)
    for x in X: P("power_pole",x,-7868,1,0)
    for y in(-42,-20,20,42):
        for a,b in zip(X,X[1:]+(X1-4,)): M.beam((a,-7868+y,419),(b,-7868+y,419),1.2,1.2,"plastic_dark",64)
    cx=2850; Q=[(cx-230,N0),(cx-176,N0+56),(cx-90,N0+80),(cx+90,N0+80),(cx+176,N0+56),(cx+230,N0)]; M.slab(Q,-4,3,"woodchip",80); [M.beam((*a,1),(*b,1),10,10,c) for a,b in zip(Q,Q[1:])]
    [M.slab([(x+5.4*math.cos(t*math.pi/4+.39),y+5.4*math.sin(t*math.pi/4+.39)) for t in range(8)],-4,5.9,c,64) for x,y in Q]
    for n,x,y,a in(("shrub_viburnum",-120,34,0),("shrub_viburnum",110,30,90),("shrub_green",0,26,40),("plant_tussock",-40,52,0),("plant_tussock",60,56,130),("plant_grass_gold",-170,22,60)): P(n,cx+x,N0+y,2,a)
    M.box((cx-150,N0+60,0),(cx-146,N0+64,40),w,64); M.box((cx-150.5,N0+59.5,30),(cx-145.5,N0+64.5,36),"painted_red",64)   # white marker post
    # ---- far edge: a dark tree line and two sheds to the north-west, instead of a fence ----
    x=-3450; TL=(dk,)       # one dark material: mixed ones read as stripes
    while x<X1-10: n=min(X1-6,x+r.uniform(380,820)); M.box((x,S+8,D-2),(n,S+r.uniform(70,100),r.uniform(225,300)),r.choice(TL),96); x=n      # tall enough to hide the black band at the foot of the sky
    y=S+8
    while y<-8150: n=min(-8140,y+r.uniform(380,760)); M.box((X1-r.uniform(70,96),y,D-2),(X1-6,n,r.uniform(225,300)),r.choice(TL),96); y=n
    for x0,x1,y0,y1,h in((4250,4880,-10270,-10090,112),(5020,5480,-10250,-10100,96)): M.box((x0,y0,D-2),(x1,y1,D+h),"roof_slate",128); M.box((x0-8,y0-8,D+h),(x1+8,y1+8,D+h+6),"corrugated_dark",64)
    # ---- the ends of the road: a cut-out of the road running on between hedges ----
    P("street_end",X1-100,-7505,-24,180,bakelighting=0); P("street_end",X0+70,-7505,-24,0,bakelighting=0)
    # ---- the road surface: fresh seal by the works at the east end, older patches ----
    M.box((-4100,N0+30,-3),(-3000,-7560,.35),"asphalt_patch",128)
    for Q in([(-1100,-7835),(-700,-7835),(-650,-7700),(-1050,-7690)],[(900,-7830),(1500,-7830),(1420,-7640),(980,-7660)],[(2950,-7730),(3500,-7740),(3460,-7560),(3000,-7580)],[(-300,-7400),(250,-7380),(230,-7200),(-280,-7210)],[(4300,-7450),(4700,-7460),(4680,-7300),(4320,-7310)]): M.slab(Q,-3,.3,"asphalt_patch",128)
    # ---- the neighbour east of the entrance: low dark corrugated-iron fence, tall hedge behind, white gate post, red letterbox ----
    FN=-6955; M.box((-6200,FN-3,-2),(-3492,FN+3,60),"corrugated_dark",64); M.box((-3300,FN-3,-2),(-3270,FN+3,60),"corrugated_dark",64); M.box((-3492,FN-6,-2),(-3480,FN+6,66),w,64)
    for x in range(-6200,-3500,300): M.box((x-3,FN+3,-2),(x+3,FN+7,58),"timber_grey",64)
    M.box((-3480,FN-2,3),(-3300,FN+2,60),"timber_brown",64); M.box((-3296,FN-14,40),(-3274,FN-3,58),"painted_red",64)       # timber gate across the drive, red letterbox; M.box((-3287,FN-16,0),(-3283,FN-12,40),"dark_metal",64)
    for k in range(4): P("hedge_long",-3790-k*430,-6862,0,90)
    for n,x,y,k in(("tree_cabbage",-3640,-6790,1.2),("shrub_yellow",-3900,-6905,1.6),("shrub_yellow",-4330,-6900,1.8),("tree_conifer",-4080,-6800,.9),("shrub_yellow",-4760,-6905,1.5),("plant_flax_big",-3560,-6900,1.)): P(n,x,y,0,r.uniform(0,360),k)
    # ---- parked cars in the east car park, nearest the street as in Street View ----
    for n,y,a in(("car_white",-6612,90),("car_red",-6436,90),("car_silver",-6260,270),("car_white",-5908,90),("car_silver",-5732,90),("car_red",-5380,270),("car_silver",-4852,90)): P(n,-2232+r.uniform(-14,14),y,.5,a+r.uniform(-3,3))
    # ---- west boundary: the belt of tall slim trees behind the hedge ----
    for k in range(10): P("tree_birch",5704,-6620+k*335+r.uniform(-40,40),0,r.uniform(0,360),r.uniform(1.55,1.85),bakelighting=0)
