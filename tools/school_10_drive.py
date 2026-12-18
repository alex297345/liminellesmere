"""Area 10: office block, driveway classrooms, shelter, covered link, lawns on the east side, the big tree and the ground round it."""
import math; from school_03_north import wall
def build(M):
    E=M.ids; c,pv,w,red,cr,g,G="concrete_agg","paving_dark","white_paint","painted_red","cream_panel","galvanised","grass_lawn"
    mesh=lambda i:i in E and E[i].type=="CMapMesh"; mats=lambda i:E[i]["meshData"]["materials"]
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    used=[(e["origin"][0],e["origin"][1]) for e in E.values() if e.type=="CMapEntity" and "origin" in e.a and "models/" in str(e["entity_properties"].get("model")) and "shared" not in str(e["entity_properties"].get("model")) and not any(k in str(e["entity_properties"].get("model")) for k in("light","bulb"))]
    def side(a0,a1,at,yaw,n,axis="y",kinds=("wall_bay_151_a","wall_bay_151_b","wall_bay_151_half_l","wall_bay_151_ribbed")):
        s=(a1-a0)/n; pos=lambda t:(at,a0+t*s,0) if axis=="y" else (a0+t*s,at,0)
        for k in range(n+1): M.prop("wall_post",pos(k),yaw)
        for k in range(n):
            x,y,_=pos(k+.5)
            if any((abs(q[0]-x)<24 and abs(q[1]-y)<s/2) if axis=="y" else (abs(q[1]-y)<24 and abs(q[0]-x)<s/2) for q in used): continue
            M.prop(kinds[k%len(kinds)],(x,y,0),yaw)
    edge=lambda P:[M.beam((*a,4),(*b,4),6,11,"timber_grey") for a,b in zip(P,P[1:])]
    # ======== office block: weatherboards all round, the user's flower mural stays ========
    for i in list(E):
        if not mesh(i) or i>9332: continue
        a,b=box_of(i)
        if a[0]>=1940 and b[0]<=2785 and a[1]>=-5012 and b[1]<=-4300 and b[2]<=210:
            if b[0]>2776: M.paint(i,"siding",64,normal=(1,0,0),maybe=True)
            if a[1]<-5006: M.paint(i,"siding",64,normal=(0,-1,0),maybe=True)
            if a[0]<1950: M.paint(i,"siding",64,normal=(-1,0,0),maybe=True)
    X=1946; M.box((X-1,-4930,96),(X+2,-4790,166),w)                             # gable window, four panes by two (49:16)
    for k in range(4):
        for z in(101,134): M.box((X-2,-4925+k*34,z),(X,-4925+k*34+28,z+27),"window_glass",64)
    # ======== the two classrooms facing the drive: pale gutters, window layout as on Street View ========
    K=["wall_bay_151_half_r"]*4+["wall_bay_151_ribbed","wall_bay_151_half_l","wall_bay_151_a","wall_bay_151_b"]
    for e in E.values():
        if e.type=="CMapEntity" and "wall_bay" in str(e["entity_properties"].get("model")) and abs(e["origin"][1]+4839)<2 and 3234<e["origin"][0]<4474: e["entity_properties"]["model"]="models/shared/%s.vmdl"%K[int((e["origin"][0]-3234)/155)]
    M.remove(*[i for i in(9974,9975,9976) if i in E])
    for x0,x1,y0,y1 in((3234,4474,-4839,-4305),(4505,5074,-4518,-4037)):
        for x,s in((x0,-1),(x1,1)):
            for k in range(1,6): y=y0+(y1-y0)*k/6; M.box((min(x,x+s*2),y-1.6,30),(max(x,x+s*2),y+1.6,178),cr,160)
            M.box((min(x,x+s*1.6),y0,102),(max(x,x+s*1.6),y1,104.5),cr,160)
    # ======== white shelter: solid ends and back, open front, benches inside (Street View, 49:16) ========
    x0,x1,y0,y1=2420,2920,-5540,-5385; m=-5470; v=[(x,y,z) for x in(x0-8,x1+8) for y,z in((y0-16,112),(y1+10,112),(y1+10,118),(m,146),(y0-16,118))]; f=[[4,3,2,1,0],[5,6,7,8,9]]+[[k,(k+1)%5,5+(k+1)%5,5+k] for k in range(5)]; mt=[w,w,w,w,"corrugated_grey","corrugated_grey",w]
    try: M.poly(v,f,mt,64)
    except AssertionError: M.poly(v,[q[::-1] for q in f],mt,64)
    M.box((x0,y1-6,-2),(x1,y1,113),w); M.box((x0+6,y1-7,4),(x1-6,y1-5.8,110),"corrugated_grey",64)
    for x in(x0,x1-7): M.box((x,y0,-2),(x+7,y1-6,113),w)
    for k in(1,2): x=x0+(x1-x0)*k/3; M.box((x-2.5,y0,0),(x+2.5,y0+5,113),g)
    for k in range(3): x=x0+26+k*160; M.box((x,y1-34,16),(x+128,y1-14,19),"timber_grey",64); [M.box((q,y1-32,0),(q+4,y1-16,16),g) for q in(x+12,x+112)]
    M.box((x0-10,y0-16,-4),(x1+10,y1,.7),c,192); [M.prop("plant_grass_gold",(x0-62,y0+30+k*44,0),k*70) for k in range(2)]
    # ======== low white wall, green panel and yellow end wall with their benches (Street View) ========
    def bench(x,y): M.box((x,y,15),(x+110,y+16,18),"timber_grey",64); [M.box((q,y+2,0),(q+4,y+14,15),g) for q in(x+12,x+94)]
    WY=-5545; M.box((3280,WY,-2),(3720,WY+12,84),w); M.box((3280,WY-.6,-2),(3720,WY+12.6,14),"dark_metal"); bench(3560,WY-20); bench(3330,WY-20)
    for x in(3268,3716): M.box((x,WY-4,-2),(x+16,WY+44,100),w)
    M.box((4020,WY+20,2),(4466,WY+25,50),"paint_panelgreen",128); bench(4230,WY+2); M.box((4470,WY-10,-2),(4480,WY+170,96),"plastic_yellow",128); M.box((4469,WY-11,94),(4481,WY+171,99),"timber_brown")
    M.box((4700,WY+20,-2),(4840,WY+84,62),"paint_darkgreen",128); M.box((4696,WY+16,62),(4844,WY+88,66),"paint_darkgreen",128); M.box((4610,WY+34,-2),(4660,WY+70,48),"galvanised",64)
    for x,y,a in((3690,-5400,270),(4900,-5560,270),(2330,-5600,270)): M.prop("lamp_post",(x,y,0),a)
    M.beam((3110,-5060,0),(3110,-5060,330),4,4,w); M.beam((3110,-5060,330),(3110,-5060,335),7,7,"plastic_yellow")
    for n,x,y,r in(("tree_cabbage",3540,-5460,0),("shrub_red" if 0 else "hedge_red",3420,-5470,90),("hedge_red",3650,-5470,90),("plant_flax_big",3790,-5500,0),("bush_clipped",3850,-5480,60),("plant_flax_big",4564,-5560,30),("plant_flax_big",4570,-5470,140),("plant_flax",4600,-5560,0),("shrub_green",4690,-5410,80),("plant_flax_big",3960,-5500,200),("tree_young",4130,-5150,0)): M.prop(n,(x,y,0),r)
    # ======== entrance gates on both drives ========
    for x,y,a in((1800,-6950,-18),(2396,-6950,-30),(4880,-6950,52)): M.prop("gate_white",(x,y,0),a)
    # ======== car park entrance: blue block walls, low hedge, kerb gardens, bike racks (Street View) ========
    bl="paint_schoolblue"; M.box((-2400,-6836,-4),(-1890,-6822,50),bl,128); M.box((-2404,-6840,48),(-1886,-6818,53),bl,128); M.box((-1890,-6900,-4),(-1872,-6818,56),bl,128)
    for x0,x1,h in((-3010,-2800,40),(-3262,-3052,54)):                                    # two separate three-sided blue block bays east of the drive, notice boards on their street faces (Street View 2026-12-18; it was one long wall and one bay)
        for a,b in(((x0,-6960),(x1,-6948)),((x0,-6880),(x1,-6868)),((x1-12,-6948),(x1,-6880)),((x0,-6948),(x0+12,-6880))): M.box((*a,-4),(*b,h),bl,128)
        M.box((x0+12,-6948,-4),(x1-12,-6880,h-8),"woodchip",80); M.prop("hedge_block",((x0+x1)/2,-6914,h-10),90)
        for x in((x0+50,x0+130) if h<50 else (x0+105,)): M.box((x-22,-6962,h-30),(x+22,-6960,h-5),"laminate_white",64)
    M.prop("gate_white",(-2796,-6900,0),-40)
    for k in range(4): M.prop("hedge_block",(-2330+k*112,-6768,0),90)
    for k in range(3): M.prop("bike_rack",(-2850,-6560+k*196,0),0)
    for k in range(9): M.prop(("shrub_green","bush_clipped","shrub_green")[k%3],(-2838,-5940+k*74,0),k*50)
    for cx in(-2180,2680):                                                        # planted kerb build-outs in the street
        P=[(cx-230,-7170),(cx-176,-7226),(cx-90,-7250),(cx+90,-7250),(cx+176,-7226),(cx+230,-7170)]; M.slab(P,-4,3,"woodchip",80); [M.beam((*a,1),(*b,1),10,10,c) for a,b in zip(P,P[1:])]; [M.slab([(x+5.4*math.cos(t*math.pi/4+.39),y+5.4*math.sin(t*math.pi/4+.39)) for t in range(8)],-4,5.9,c,64) for x,y in P]      # round joints close the gaps between kerb pieces
        for n,x,y,r in(("shrub_viburnum" if cx<0 else "shrub_green",-112,-7204,0),("shrub_viburnum" if cx<0 else "shrub_green",118,-7204,90),("plant_grass_gold",-30,-7208,0),("plant_grass_gold",14,-7216,60),("plant_tussock",56,-7204,130),("plant_tussock",-176,-7192,0)): M.prop(n,(cx+x,y,2),r)
    # ======== covered link and its three-cornered roof behind the office ========
    ya,yb=-3806,-3717; M.box((2900,ya,141),(4400,yb,147),cr,160)
    for y in(ya,yb-5): M.box((2900,y,138),(4400,y+5,152),w)
    M.slab([(3000,ya+2),(3400,ya+2),(3296,-4290),(3204,-4290)],141.3,146.7,cr,160)
    for a,b in(((3000,ya),(3204,-4290)),((3400,ya),(3296,-4290))): M.beam((*a,145),(*b,145),5,13,w)
    for x in range(2920,4400,184): M.box((x-3,ya+5,0),(x+3,ya+11,140),red)
    for x,y in((3102,-4040),(3348,-4040),(3208,-4278),(3290,-4278)): M.box((x-3,y-3,0),(x+3,y+3,141),red)
    M.box((2860,-3812,-4),(4420,-3713,.8),c,192); M.slab([(3010,-3812),(3390,-3812),(3300,-4304),(3200,-4304)],-4,.7,c,192)
    # ======== lawns and gardens east of the buildings ========
    M.box((2850,-4860,-4),(3190,-3830,.5),G,256); M.box((4040,-3700,-4),(5370,-2480,.6),G,256); M.box((4484,-4640,-4),(5370,-3700,.6),G,256)
    for n,x,y,r in(("hedge_tall",4570,-4650,0),("tree_light",2990,-4620,0),("shrub_green",3120,-4420,40),("plant_flax_big",3110,-4560,0),("tree_conifer",5180,-2900,70),("tree_big",4420,-2900,120)): M.prop(n,(x,y,0),r)
    # ======== outside walls of the red-roofed building on the drive and garden sides ========
    for i,n in((917,(0,1,0)),(917,(1,0,0)),(912,(1,0,0)),(911,(1,0,0))): M.paint(i,cr,160,normal=n,maybe=True)
    wall(M,2108,3936,-1151,90,11,166,{2:"wall_bay_166_ribbed",6:"wall_bay_166_ribbed",8:"wall_bay_166_plain"}); side(-3200,-1631,3936,0,10); side(-3712,-3328,3936,0,2); side(-1503,-1151,3936,0,2,kinds=("wall_bay_151_ribbed","wall_bay_151_a"))
    # ======== small red-roofed shed beside the storage building ========
    x0,x1,y0,y1=4330,4650,-2290,-2020; M.box((x0,y0,-4),(x1,y1,118),"siding",64); m=(y0+y1)/2; v=[(x,y,z) for x in(x0-12,x1+12) for y,z in((y0-16,117),(y1+16,117),(m,172))]; f=[[2,1,0],[3,4,5],[0,1,4,3],[1,2,5,4],[2,0,3,5]]; mt=["siding","siding",w,"roof_red","roof_red"]
    try: M.poly(v,f,mt,64)
    except AssertionError: M.poly(v,[q[::-1] for q in f],mt,64)
    M.box((x0-3,-2190,0),(x0+1,-2120,100),"paint_darkgreen",128)
    # ======== the big tree and the ground round it, traced from the photo ========
    M.box((2420,-660,-4),(3462,52,.6),G,256); M.slab([(2700,-680+60),(3250,-620),(3330,-420),(3200,-230),(2760,-220),(2640,-420)],-4,2,"woodchip",80)
    for x,y,r in((2838,-452,0),(3076,-408,130)): M.prop("tree_big",(x,y,0),r)
    M.box((2044,-662,-4),(2416,104,.6),pv,256)
    # the garden in front of the ramp (the user's video frames and the outline drawn in note 118): a triangle with rounded corners, a walkable gap between it
    # and the ramp's guardrail, its south-west corner held by a short wall of upright logs with a patch of brick paving beyond; roses and low shrubs.
    # Then the asphalt path east along the building (note 100)
    R=[(2056,-60),(2062,-38),(2085,-24),(2120,-12),(2375,-10),(2395,-25),(2405,-52),(2395,-85),(2330,-143),(2230,-232),(2130,-300),(2085,-330),(2066,-326),(2059,-300)]
    M.slab(R,-4,5,"woodchip",80); edge(R+R[:1])
    def logs(chain,n_):
        k=0; d0=4
        for a_,b_ in zip(chain,chain[1:]):
            L=math.hypot(b_[0]-a_[0],b_[1]-a_[1]); u=((b_[0]-a_[0])/L,(b_[1]-a_[1])/L)
            while d0<L and k<n_: x,y=a_[0]+u[0]*d0,a_[1]+u[1]*d0; M.box((x-4.4,y-4.4,-2),(x+4.4,y+4.4,22-1.8*k+(k%2)*1.5),"timber_grey",64); d0+=9; k+=1
            d0-=L
    logs([(2085,-330),(2130,-300),(2230,-232)],7); logs([(2085,-330),(2066,-326),(2059,-300),(2056,-200)],6)
    M.slab([(2040,-345),(2095,-340),(2120,-380),(2080,-420),(2035,-395)],-4,.95,"brick_paver",64)
    for n,x,y,r in(("plant_redflower",2120,-80,0),("plant_redflower",2310,-50,70),("plant_redflower",2150,-170,140),("shrub_pink",2210,-62,30),("shrub_pink",2235,-140,200),("shrub_green",2345,-88,0),("bush_clipped",2105,-240,60),("plant_tussock",2090,-300,0),("shrub_green",2082,-130,120)): M.prop(n,(x,y,5),r)
    M.box((2416,-95,-4),(3560,110,1.2),pv,256)
    B=[i for i in(7509,) if mesh(i)]
    for k,(n,x,y) in enumerate((("tree_light",2260,-820),("tree_light",2300,-1000),("tree_conifer",2440,-800),("shrub_green",2210,-930),("plant_flax_big",2560,-760),("shrub_green",2700,-960),("bush_clipped",2860,-780),("plant_flax_big",3010,-930),("shrub_green",3160,-800),("plant_tussock",2620,-1040),("plant_tussock",2940,-1060),("tree_conifer",3440,-900),("tree_light",3640,-950),("shrub_green",3300,-1030),("plant_flax_big",3800,-820))): M.prop(n,(x,y,5),k*53)
    # ======== street-side gable of the car park classroom: its two windows and the clipped bushes (Street View) ========
    for a,b in((-1404,-1336),(-1230,-1112)):
        M.box((a-5,-5705,79),(b+5,-5700,127),w); n=2 if b-a>80 else 1
        for k in range(n): M.box((a+(b-a)*k/n+1.5,-5706,83),(a+(b-a)*(k+1)/n-1.5,-5704,123),"window_glass",96)
    for x in(-1420,-1330,-1240): M.prop("shrub_green",(x,-5766,0),x)
    for k in range(9): M.prop(("bush_clipped","shrub_green","hedge_green")[k%3],(-3000+(k%2)*24,-6720+k*86,0),k*40)
