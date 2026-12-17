"""Area 3: ramp and porch, north lawns, two classroom blocks, courts. Positions traced from the aerial photo."""
import math; from school_00_align import P,WEST,EAST
def wall(M,a0,a1,c,yaw,n,w,special={},axis="x",windows="ab"):
    """posts and n window sections along a wall; a0..a1 run along `axis`, c is the wall face"""
    s=(a1-a0)/n; at=lambda t:(a0+t*s,c,0) if axis=="x" else (c,a0+t*s,0)
    for k in range(n+1): M.prop("wall_post",at(k),yaw)
    for k in range(n): M.prop(special.get(k,"wall_bay_%d_%s"%(w,windows[k%len(windows)])),at(k+.5),yaw)
def rail(M,a,b,kind,gap=60,h=44):
    """railing from a to b, both points on the walking surface"""
    L=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5; n=max(1,round(L/gap)); Q=[tuple(a[j]+(b[j]-a[j])*k/n for j in range(3)) for k in range(n+1)]; up=lambda p,z:(p[0],p[1],p[2]+z)
    if kind=="timber":
        for p in Q: M.beam(up(p,-8),up(p,h+3),5.5,5.5,"timber_grey")
        for z in(h-2,h*.62,h*.3): M.beam(up(a,z),up(b,z),2.4,6,"timber_grey")
    else:
        for p in Q: M.beam(up(p,-4),up(p,h),2.2,2.2,kind)
        for z in(h,h*.55): M.beam(up(a,z),up(b,z),2.6,2.6,kind)
def build(M):
    posts=[i for i,e in M.ids.items() if e.type=="CMapMesh" and any("plywood02" in m for m in e["meshData"]["materials"]) and e["origin"][1]>1690 and -2500<e["origin"][0]<1900]
    rails=[i for i,e in M.ids.items() if e.type=="CMapEntity" and "metal_railing" in str(e["entity_properties"].get("model")) and -760<e["origin"][0]<-540 and 1210<e["origin"][1]<1700]
    M.remove(*posts,*rails,9205); G,c="grass_lawn","concrete_agg"
    # ---- ground ----
    for i in list(M.ids):
        if M.ids[i].type=="CMapMesh" and max(M.verts(M.ids[i])[:,2])<1 and any("grass" in m for m in M.ids[i]["meshData"]["materials"]): M.paint(i,G,256)
    M.paint(9178,G,256); M.paint(9176,G,256); M.resize(3732,(-1190,-476,-8),(-929,1150,0)); M.resize(3733,(-930,1212,-8),(-534,2130,0))
    for a,b in(((-3352,2189),(-2434,3256)),((-2434,2430),(-534,3256)),((-1190,1150),(-929,2430)),((-929,2130),(-534,2430)),((-534,2983),(2400,3256)),((167,2430),(2400,2983)),((1632,1686),(2400,2430)),((-3352,3256),(2400,9000)),((2400,3444),(5790,9000)),((5380,-1848),(5790,3444))): M.box((*a,-8),(*b,0),G,256)
    M.slab([(-470,2130),(1880,2080),(1880,2146),(-300,2200)],-4,.6,c,192); M.slab([(-2160,2110),(-534,2110),(-470,2130),(-470,2262),(-2160,2262)],-4,.6,c,192)      # paths in front of the two blocks
    M.slab([(-534,1686),(-470,1686),(-240,2130),(-240,2850),(-400,2850),(-470,2700),(-470,2130),(-534,2130)][:0] or [(-534,2000),(-240,2130),(-240,2850),(-470,2850),(-534,2262)],-4,.5,c,192)
    M.slab([(-400,2850),(-240,2850),(-235,5150),(-396,5150)],-4,.6,c,192); M.slab([(-240,2620),(70,2880),(188,2880),(188,3010),(40,3010),(-240,2790)],-4,.7,c,192)      # north path; branch to the court gate
    M.slab([(-860,1370),(-676,1370),(-676,1712),(-810,1712)],-4,1,G,256)
    # ---- ramp and porch ----
    M.paint(4264,"deck_grey",64); [M.paint(i,"deck_grey",64) for i in(4260,4261,4262,4263)]; M.paint(4350,"painted_red",128,old="metal_basic_1"); M.paint(4351,"painted_red",64); M.paint(4352,"painted_red",64)
    for x in(-664,-549): rail(M,(x,1352,32),(x,1690,0),"timber",68)
    for y in(1219,1346): M.beam((-672,y,60),(-742,y,34),2,7,"white_paint"); M.beam((-742,y,0),(-742,y,36),4,4,"painted_red")
    for x,z in((-681,24),(-697,16),(-713,8)): M.box((x-1.5,1219,z-1),(x+1.5,1345,z+.6),"white_paint")
    # ---- roofs and north wall of the yard building ----
    M.paint(24,"cream_panel",128,normal=(0,1,0)); M.paint(24,"cream_panel",128,normal=(-1,0,0))
    for i,ends in((469,0),(467,1),(466,1),(7898,0)):
        M.paint(i,"roof_yellow",64)
        for s in(1,-1): M.paint(i,"cream_panel",160,normal=(0,s,0) if ends else (s,0,0)); M.paint(i,"painted_red",128,normal=(s,0,0) if ends else (0,s,0))
        M.paint(i,"cream_panel",160,normal=(0,0,-1))
    wall(M,-540,1372,1696,90,11,166,{2:"wall_bay_166_ribbed",6:"wall_bay_166_ribbed"})
    # ---- the two classroom blocks ----
    for lo,up,rf,x0,x1,(mx,my),door in((9151,9152,9153,-2430,-844,WEST,5),(9179,9180,9181,153,1739,EAST,3)):
        x0,x1,F,K=x0+mx,x1+mx,2430+my,2974+my
        for n in((0,1,0),(0,-1,0),(1,0,0),(-1,0,0)): M.paint(up,"cream_panel",160,normal=n); M.paint(lo,"painted_red",128,normal=n)
        M.paint(rf,"cream_ribbed",64); wall(M,x0,x1,F,270,10,151,{door:"wall_bay_door",8 if door==5 else 0:"wall_bay_151_ribbed"}); wall(M,x0,x1,K,90,10,151,{2:"wall_bay_151_ribbed",7:"wall_bay_151_ribbed"})
        s=(x1-x0)/10; dx=x0+(door+.5)*s; L,R=dx-74,dx+74; y=F-14
        M.box((L,y-84,0),(R,y,32),"deck_grey",64); [M.box((L-12*(3-k),y-84,0),(L-12*(2-k),y,8*(k+1)),"deck_grey",64) for k in range(3)]
        M.poly([(R,y-64,0),(R+330,y-64,0),(R+330,y,0),(R,y,0),(R,y-64,32),(R,y,32)],[[0,3,2,1],[4,1,2,5],[0,1,4],[3,5,2],[0,4,5,3]],["deck_grey"]*5,64)
        rail(M,(R,y-64,32),(R+330,y-64,0),"white_paint",66); rail(M,(L+2,y-82,32),(R,y-82,32),"white_paint",74); rail(M,(L+2,y-82,32),(L-40,y-82,6),"white_paint",40)
    ex=153+EAST[0]; M.prop("wheelie_bin_green",(ex+3*158.6-62,2217,0),270); wx=-844+WEST[0]
    for x in(wx-62,wx-32): M.prop("fountain_steel",(x,2239,0))
    # ---- trees, shed ----
    for x,y,a in((0,2330,20),(-1010,1690,140),(-1480,1490,250)): M.prop("tree_big",(x,y,0),a)
    M.prop("bush_clipped",(wx+52,2880,0)); [M.prop("plant_tussock",(x,y,0),a) for x,y,a in((wx+36,2820,0),(wx+44,2945,90),(wx+30,2760,40),(-520,1730,200))]
    sx,sy=-150,3110; M.poly([(sx,sy,0),(sx+130,sy,0),(sx+130,sy+84,0),(sx,sy+84,0),(sx,sy,112),(sx+130,sy,98),(sx+130,sy+84,98),(sx,sy+84,112)],[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],["paint_darkgreen","galvanised"]+["paint_darkgreen"]*4,128)
    M.beam((sx-5,sy+42,114),(sx+135,sy+42,100),94,3,"galvanised")
    for k,y in enumerate((3300,3640,3960,4270,4600,4930)): M.prop("tree_conifer",(40+18*(k%2),y,0),k*67)
    # ---- courts, traced from the photo ----
    (X1,Y0),(X0,Y1)=P(188,1835),P(1115,2205); M.box((X0,Y0,-6),(X1,Y1,.8),"asphalt",256); Y,Wt="plastic_yellow","white_paint"
    def ln(a,b,m): (ax,ay),(bx,by)=P(*a),P(*b); M.beam((ax,ay,.75),(bx,by,.75),3.4,1,m)
    def rect(x0,x1,y0,y1,m): ln((x0,y0),(x1,y0),m); ln((x0,y1),(x1,y1),m); ln((x0,y0),(x0,y1),m); ln((x1,y0),(x1,y1),m)
    for x0,x1 in((392,556),(575,738),(757,920),(938,1101)):                                        # four netball courts
        rect(x0,x1,1870,2200,Y); ln((x0,1978),(x1,1978),Y); ln((x0,2088),(x1,2088),Y); cx=(x0+x1)/2
        for y,s in((1870,1),(2200,-1)):
            A=[(cx+52*math.cos(math.pi*k/10),y+s*52*math.sin(math.pi*k/10)) for k in range(11)]; [ln(A[k],A[k+1],Y) for k in range(10)]; M.prop("hoop_netball",(*P(cx,y-s*1),0),90 if s>0 else 270)
    for x0,x1 in((526,643),(678,795),(842,959),(993,1110)):                                         # four tennis courts
        rect(x0,x1,1907,2161,Wt); cx=(x0+x1)/2; ln((x0+15,1907),(x0+15,2161),Wt); ln((x1-15,1907),(x1-15,2161),Wt); ln((x0+15,1965),(x1-15,1965),Wt); ln((x0+15,2102),(x1-15,2102),Wt); ln((cx,1965),(cx,2102),Wt)
        (a,y),(b,_)=P(x1+6,2033),P(x0-6,2033); [M.beam((x,y,0),(x,y,58),5,5,"paint_darkgreen") for x in(a,b)]; M.box((a,y-.6,5),(b,y+.6,54),"plastic_dark"); M.box((a,y-1,53),(b,y+1,57),Wt)
    for x,y,a in((285,1863,90),(285,2157,270),(210,1975,180),(360,1977,0),(210,2085,180),(363,2087,0)): M.prop("hoop_basketball",(*P(x,y),0),a)
    n=int((X1-X0)/120)                                                                             # fence on the school side and beside the trees
    for k in range(n): M.prop("chainlink_120",(X0+60+120*k,Y0-2,0),90)
    for k in range(int((Y1-Y0)/120)): M.prop(*(("chainlink_gate",(X0-2,Y0+50,0)) if k==0 else ("chainlink_120",(X0-2,Y0+40+120*k,0))))
    M.prop("wheelie_bin_yellow",(X0-36,Y0+128,0),180)
