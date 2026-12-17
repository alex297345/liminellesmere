"""Area 6: the asphalt court between the two classroom blocks, and the lane to the long building, its ramps, porches and end yard."""
from school_03_north import wall, rail
def build(M):
    E=M.ids; c,g,w,red,cr,dk="concrete_agg","galvanised","white_paint","painted_red","cream_panel","deck_grey"; dx="deck_across"
    mesh=lambda i:E[i].type=="CMapMesh"
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def find(lo,hi): return [i for i in list(E) if mesh(i) and (lambda a,b:all(a[k]>=lo[k]-2 and b[k]<=hi[k]+2 for k in range(3)))(*box_of(i))]
    model=lambda i:E[i]["entity_properties"].get("model","") if E[i].type=="CMapEntity" else ""
    class Side:
        """a wall seen from outside: s runs along it, d is the distance out from it"""
        def __init__(q,f,yaw): q.f,q.yaw=f,yaw
        def box(q,s0,s1,d0,d1,z0,z1,m,rep=128):
            a,b=q.f(s0,d0),q.f(s1,d1); return M.box((min(a[0],b[0]),min(a[1],b[1]),z0),(max(a[0],b[0]),max(a[1],b[1]),z1),m,rep)
        def prop(q,n,s,d,z=0,turn=0): return M.prop(n,(*q.f(s,d),z),q.yaw+turn)
        def rail(q,a,b,kind,gap=74,h=44): rail(M,(*q.f(a[0],a[1]),a[2]),(*q.f(b[0],b[1]),b[2]),kind,gap,h)
        def beam(q,a,b,wd,h,m,rep=64): M.beam((*q.f(a[0],a[1]),a[2]),(*q.f(b[0],b[1]),b[2]),wd,h,m,rep)
        def ramp(q,s0,s1,d0,d1,h,m,rep=128):
            """from the ground at s0 up to h at s1"""
            v=[(*q.f(s0,d0),0),(*q.f(s1,d0),0),(*q.f(s1,d1),0),(*q.f(s0,d1),0),(*q.f(s1,d0),h),(*q.f(s1,d1),h)]; f=[[0,3,2,1],[0,4,5,3],[1,2,5,4],[0,1,4],[3,5,2]]
            try: M.poly(v,f,[m]*5,rep)
            except AssertionError: M.poly(v,[x[::-1] for x in f],[m]*5,rep)
        def porch(q,s0,s1,depth=80,floor=32,fm=c):
            """recessed-looking entrance: two solid side walls, flat roof with a red edge, open front"""
            q.box(s0+1,s1-1,6,depth,-4,floor,fm,64 if fm in(dk,dx) else 128)
            for s in(s0,s1): q.box(s-3,s+3,14,depth-4,floor-14,133,cr,160); q.box(s-4,s+4,depth-5,depth+2,floor-14,133,red)
            q.box(s0-8,s1+8,6,depth+8,132.5,137,cr,160); q.box(s0-10,s1+10,depth+7,depth+10,129,142,red)
            for s in(s0-10,s1+7): q.box(s,s+3,14,depth+7,129,142,red)
            q.box(s0-7,s1+7,6,depth+7,137,139.5,"corrugated_grey",64)
        def steps(q,s0,s1,d,n,h,tread,m):
            """n steps down from a landing of height h whose front edge is at d"""
            for k in range(n): q.box(s0,s1,d,d+tread*(n-k),0 if k else -3,h*(k+1)/(n+1),m,64 if m in(dk,dx) else 128)
        def bed(q,s0,s1,d0,d1):
            q.box(s0,s1,d0,d1,-3,5,"woodchip",80)
            for a,b in(((s0,d1),(s1,d1)),((s0,d0),(s0,d1)),((s1,d0),(s1,d1))): q.beam((*a,5),(*b,5),6,12,"timber_grey")
    N=Side(lambda s,d:(s,1440-d),270); NB=Side(lambda s,d:(s,1984+d),90); S=Side(lambda s,d:(s,676+d),90); SB=Side(lambda s,d:(s,132-d),270); L=Side(lambda s,d:(4004-d,s),180)
    # ---- the two classroom blocks: walls, roofs ----
    M.remove(*[i for i in list(E) if mesh(i) and any("plywood02" in m for m in E[i]["meshData"]["materials"]) and (lambda a,b:a[0]>2030 and b[0]<3650 and a[1]>100 and b[1]<2010)(*box_of(i))])
    for lo,up,rf in((9126,9127,9128),(7505,7506,7507)):
        for n in((0,1,0),(0,-1,0),(1,0,0),(-1,0,0)): M.paint(up,cr,160,normal=n); M.paint(lo,red,128,normal=n)
        M.paint(rf,"cream_ribbed",64)
        for s in(1,-1): M.paint(rf,red,128,normal=(0,s,0),maybe=True); M.paint(rf,cr,160,normal=(s,0,0),maybe=True)
        M.paint(rf,cr,160,normal=(0,0,-1),maybe=True)
    x0,x1=2042,3636; p=(x1-x0)/10; X=lambda k:x0+k*p; hl,hr="wall_bay_151_half_l","wall_bay_151_half_r"
    wall(M,x0,x1,1440,270,10,151,{0:hl,4:"wall_bay_porch",5:hl,8:"wall_bay_door",9:"wall_bay_151_ribbed"})
    wall(M,x0,x1,676,90,10,151,{0:hl,2:"wall_bay_glassdoor_r",5:hr,7:"wall_bay_glassdoor_l",8:"wall_bay_door",9:"wall_bay_151_ribbed"})
    wall(M,x0,x1,1984,90,10,151,{2:"wall_bay_151_ribbed",5:hr,8:"wall_bay_glassdoor_r",9:"wall_bay_door"}); wall(M,x0,x1,132,270,10,151,{1:"wall_bay_151_ribbed",6:"wall_bay_151_ribbed"})
    def gable(x,s,y0,y1,louvre):
        """end wall: cover strips, and a band of high louvre windows"""
        for k in range(1,5): y=y0+(y1-y0)*k/5; M.box((min(x,x+s*2),y-1.6,30),(max(x,x+s*2),y+1.6,178),cr,160)
        if louvre:
            a,b=(y0+y1)/2-100,(y0+y1)/2+100; M.box((min(x,x+s*3),a,146),(max(x,x+s*3),b,178),w)
            for k in range(4): q=a+4+k*49; M.box((min(x,x+s*4),q,150),(max(x,x+s*4),q+45,174),"glass_pale",64)
    for y0,y1 in((1440,1984),(132,676)):
        for x,s in((3636,1),(2042,-1)): gable(x,s,y0,y1,s>0)
    # ---- north block: ramp, porch with four steps, hedges, second door ----
    s0,s1=X(4),X(5); N.porch(s0,s1); N.box(s0-64,s1-1,80,138,-4,32,c); N.box(s0-64,s0-3,18,80,-4,32,c); N.steps(s0+8,s1-1,138,3,32,13,c)
    N.ramp(2078,s0-64,18,92,32,c); N.box(2040,2078,10,96,-4,.8,c)
    N.rail((2078,90,0),(s0-64,90,32),g); N.rail((2078,22,0),(s0-8,22,32),g); N.rail((s0-64,90,32),(s0-64,134,32),g,44); N.rail((s0-64,134,32),(s0+4,134,32),g)
    for s in(s0+10,s1-4): N.rail((s,134,32),(s,178,4),w,44); N.rail((s,178,4),(s,190,4),w,12)
    N.rail((s1-4,84,32),(s1-4,134,32),w,50)
    # ---- south block, far side (note 97): the same porch, landing, steps and ramp as the north block. The ramp runs from the west corner, as in the user's video frames of 2026-12-17 ----
    SB.porch(s0,s1); SB.box(s0-64,s1-1,80,138,-4,32,c); SB.box(s0-64,s0-3,18,80,-4,32,c); SB.steps(s0+8,s1-1,138,3,32,13,c)
    SB.ramp(2078,s0-64,18,92,32,c); SB.box(2040,2078,10,96,-4,.8,c)
    SB.rail((2078,90,0),(s0-64,90,32),g); SB.rail((2078,22,0),(s0-8,22,32),g); SB.rail((s0-64,90,32),(s0-64,134,32),g,44); SB.rail((s0-64,134,32),(s0+4,134,32),g)
    for s in(s0+10,s1-4): SB.rail((s,134,32),(s,178,4),w,44); SB.rail((s,178,4),(s,190,4),w,12)
    SB.rail((s1-4,84,32),(s1-4,134,32),w,50)
    N.bed(X(5)+12,X(8)-12,16,74); [N.prop("seat_planter",X(5)+90+k*150,88) for k in range(3)]
    N.prop("hedge_green",X(5)+78,44); N.prop("shrub_green",X(6)+50,54); N.prop("bush_clipped",X(7)-20,44); N.prop("shrub_green",X(7)+84,54,0,90)
    N.porch(X(8),X(9),floor=30,fm=dx); N.steps(X(8)+6,X(9)-6,80,2,30,13,dx); N.prop("hedge_tall",X(9)+76,50); N.prop("hedge_tall",3674,34,0,90)
    # ---- north block, back: corner porch, gate, landing at the next door ----
    NB.porch(X(9),X(10),floor=30,fm=dx); NB.steps(X(9)+6,X(10)-6,80,2,30,13,dx); a=X(9)-74; NB.box(a-62,a+58,8,84,18,31,dx,64); [NB.box(q-3,q+3,u-3,u+3,-4,18,"timber_grey") for q in(a-56,a+52) for u in(16,76)]
    for k in range(2): NB.box(a-118+26*k,a-92+26*k,14,78,(8,19)[k],(11,22)[k],dx,64); [NB.box(a-114+26*k,a-96+26*k,u,u+4,-2,(8,19)[k],"timber_grey") for u in(18,70)]
    M.slab([(2042,2004),(3470,2004),(3470,2174),(2400,2174),(2042,2174)],-4,.8,"grass_lawn",256); M.box((2400,2174,-4),(4004,2600,.8),"grass_lawn",256)
    M.prop("chainlink_gate_low",(3462,2124,0),0)
    def fence(a,b,y): 
        for k in range(int((b-a)/96)+1): M.box((a+96*k-3 if a+96*k<b else b-6,y+3,-4),(a+96*k+3 if a+96*k<b else b,y+9,100),"timber_grey")
        M.box((a,y-2,2),(b,y+2,106),dk,72); [M.box((a,y+2,z),(b,y+5,z+5),"timber_grey",64) for z in(22,82)]
    fence(3460,4002,2176)
    for n,x,y,r in(("tree_big",3330,2420,40),("tree_big",3800,2470,160)): M.prop(n,(x,y,0),r)
    # ---- south block: fern corner, porch, glazed door, beds, seats ----
    S.porch(X(8),X(9),depth=78); S.steps(X(8)+6,X(9)-6,78,3,32,12,c)
    S.box(X(9)+10,3690,14,104,-3,4,"woodchip",80); S.prop("tree_fern",X(9)+92,94); [S.prop(n,s,d,2,t) for n,s,d,t in(("plant_flax",X(9)+54,84,0),("plant_tussock",X(9)+92,88,40),("shrub_green",3650,60,20),("plant_flax",X(9)+120,50,80))]
    S.prop("hedge_green",3674,-40,0,90); S.prop("hedge_green",3674,-160,0,90)
    S.prop("timber_steps",X(7)+p/2-48,10); S.bed(X(5)+10,X(7)-12,16,62); S.prop("shrub_green",X(6)-6,54,2); S.prop("plant_tussock",X(5)+92,42,4); S.prop("plant_tussock",X(5)+50,40,4,70); S.prop("shrub_green",X(6)+104,54,2,120)
    S.prop("timber_steps",X(2)+p/2+48,10); S.box(X(3)+6,X(5)-10,16,46,-3,3,"woodchip",80); [S.prop("seat_planter",X(3)+72+k*124,56) for k in range(2)]; S.box(X(0)+4,X(2)-8,16,56,-3,3,"woodchip",80); S.prop("bush_clipped",X(1)-30,38); S.prop("plant_tussock",X(1)+60,38,2)
    # ---- the two planters with seats round them ----
    def planter(a0,b0,a1,b1,seats):
        M.box((a0,b0,-4),(a1,b1,6),"woodchip",80)
        for a,b in(((a0,b0),(a1,b0)),((a1,b0),(a1,b1)),((a1,b1),(a0,b1)),((a0,b1),(a0,b0))): M.beam((*a,5),(*b,5),7,14,"timber_grey")
        for k,(yaw,n) in enumerate(seats):
            for j in range(n):
                t=(j+.5)*119; M.prop("seat_planter",{0:(a1+10,b0+t,0),180:(a0-10,b0+t,0),90:(a0+t,b1+10,0),270:(a0+t,b0-10,0)}[yaw],yaw)
    planter(3140,936,3497,1174,((90,3),(270,3),(0,2),(180,2))); planter(2106,908,2344,1146,((0,2),(270,2)))
    for x,y,r in((3202,1014,90),(3202,1098,94),(3316,1010,88),(3316,1100,90)): M.prop("hedge_red",(x,y,4),r)
    M.prop("tree_columnar",(3262,1056,4),30); M.prop("tree_young",(3436,1076,4),80); M.prop("shrub_green",(3424,990,4),0); [M.prop("plant_flax",(x,y,4),r) for x,y,r in((3180,960,0),(3290,958,60),(3390,1146,120),(3250,1152,200))]
    for n,x,y,r in(("tree_light",2196,1058,10),("tree_light",2290,976,150),("shrub_green",2158,960,0)): M.prop(n,(x,y,4),r)
    M.prop("picnic_table_long",(2420,1010,0),12)
    # ---- painted square, two boxes by two ----
    qx,qy,qs=(2611,2781,2951),(894,1064,1234),3.4
    for x in qx: M.beam((x,qy[0]-1.7,.4),(x,qy[2]+1.7,.4),qs,1.2,w)
    for y in qy: M.beam((qx[0]-1.7,y,.5),(qx[2]+1.7,y,.5),qs,1.2,w)
    # ---- lawn west of the court ----
    M.slab([(1660,1470),(1958,1470),(1958,1686),(1640,1686)],-4,.8,"grass_lawn",256); M.slab([(1958,1400),(2036,1400),(2036,2174),(1958,2174)],-4,.6,c,192); M.prop("tree_big",(1765,1850,0),210)
    # ---- long building: red gutters, first door moved into its porch ----
    top=[i for i in list(E) if mesh(i) and (lambda a,b:3970<a[0]<3990 and 4480<b[0]<4500 and a[2]>170)(*box_of(i))]
    for i in top: [M.paint(i,red,128,normal=(s,0,0),maybe=True) for s in(1,-1)]
    M.remove(*find((3895,890,-2),(3995,1025,34)),*find((3895,1685,-2),(3995,1820,34)))
    lp=(2306-402)/12; Y=lambda k:402+k*lp; bays={round(Y(k+.5)):n for k,n in((0,"wall_bay_151_ribbed"),(1,"wall_bay_door"),(3,"wall_bay_151_a"),(8,"wall_bay_porch"))}
    for i in list(E):
        if "wall_bay" in model(i) and abs(E[i]["origin"][0]-4004)<2 and round(E[i]["origin"][1]) in bays: E[i]["entity_properties"]["model"]="models/shared/%s.vmdl"%bays[round(E[i]["origin"][1])]
    for k in range(1,6): x=4004+464*k/6; M.box((x-1.6,400,30),(x+1.6,402,178),cr,160)
    for a,b,z0,z1 in((4092,4150,84,136),(4376,4408,104,126)): M.box((a-4,398.6,z0-4),(b+4,402,z1+4),w); M.box((a,397.8,z0),(b,402,z1),"glass_pale",64)
    M.box((4008,396,-2),(4464,404,10),c,128)
    # timber ramp to the first porch
    s0,s1=Y(1),Y(2); L.porch(s0,s1,floor=30,fm=dk); r0,r1=206,s0-18; d0,d1=82,168
    L.ramp(r0,r1,d0+6,d1-6,30,"deck_across",64); L.box(r1,s1+4,81,d1-6,20,30,"deck_across",64); [L.box(q-4,q+4,u-4,u+4,-4,20,"timber_grey") for q in(r1+10,s1-6) for u in(90,154)]
    for d in(d0+3,d1-3): L.beam((r0,d,0),(r1,d,30),5,12,"timber_grey"); L.rail((r0,d,0),(r1 if d<100 else s0+38,d,30),w,78) if d<100 else (L.rail((r0,d,0),(r1,d,30),w,78),L.rail((r1,d,30),(s0+34,d,30),w,60))
    L.rail((s1+2,d1-4,30),(s1+2,84,30),w,78); L.steps(s0+42,s1-2,d1-6,3,30,12,dk)
    L.box(r0-150,r0,74,d1+6,-4,.7,"asphalt",256)
    # shrub bed with a sleeper edge and a bench
    L.bed(s1+14,Y(4)-6,16,66); [L.prop(n,s,54,3,t) for n,s,t in(("shrub_green",s1+64,20),("bush_clipped",s1+140,0),("shrub_green",s1+214,90),("plant_tussock",s1+270,0))]; [L.prop("seat_planter",s1+84+k*124,80) for k in range(2)]
    # concrete ramp to the second porch
    s0,s1=Y(8),Y(9); L.porch(s0,s1); r0,r1=Y(4)+30,s0-70
    L.ramp(r0,r1,20,112,32,c); L.box(r1,s0-3,18,200,-4,32,c); L.box(s0-3,s1+3,80,200,-4,32,c); L.box(r0-60,r0,16,116,-4,.8,c)
    L.rail((r0,24,0),(s0-8,24,32),g); L.rail((r0,110,0),(r1,110,32),g); L.rail((r1+2,110,32),(r1+2,196,32),g,60); L.rail((r1+2,196,32),(s0+20,196,32),g,60); L.rail((s1,196,32),(s1,86,32),g); L.rail((s0+136,196,32),(s1,196,32),g,40)
    L.steps(s0+22,s0+134,200,3,32,14,c); [L.rail((s,198,32),(s,244,4),g,46) for s in(s0+22,s0+134)]
    # ---- lane: path, hedge along the south block's end, lawn and block wall at the south end ----
    M.box((3740,130,-4),(3832,1010,.6),c,192)
    for k in range(4): M.prop("hedge_green",(3700,220+k*116,0),0)
    G="grass_lawn"; M.box((3930,-174,-4),(4400,16,.9),G,256); M.box((4004,16,-4),(4400,70,.7),"asphalt",256); M.box((3932,70,-4),(4400,400,.9),G,256)
    M.box((3980,-190,-4),(4402,-174,112),"concrete_block",64); M.box((3978,-192,112),(4402,-172,116),c,128)
    for i in find((3475,-580,-6),(3975,-190,152)):
        if (box_of(i)[1]-box_of(i)[0])[0]>300: M.paint(i,"concrete_block",64)
        else: M.remove(i)
    for i in find((3465,-590,148),(3985,-180,164)): [M.paint(i,red,128,normal=n) for n in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))]
    M.box((3476,-580,132),(3975,-192,150.5),cr,160); M.beam((3977,-190,0),(3977,-190,150),4,4,w)
    for i in find((4396,-180,-6),(5176,216,152)): M.paint(i,"siding",64) if (box_of(i)[1]-box_of(i)[0])[0]>300 else M.remove(i)
    for i in find((4386,-190,148),(5186,226,164)): M.remove(i)
    v=[(x,y,z) for x in(4386,5187) for y,z in((-192,150),(230,150),(230,157),(19,216),(-192,157))]; f=[[4,3,2,1,0],[5,6,7,8,9]]+[[i,(i+1)%5,5+(i+1)%5,5+i] for i in range(5)]; m=["siding","siding",w,red,red,red,red]
    try: M.poly(v,f,m,64)
    except AssertionError: M.poly(v,[q[::-1] for q in f],m,64)
    M.box((4397,-152,0),(4401,-100,102),"plastic_dark"); [M.box((4396,a,0),(4401,b,106),w) for a,b in((-156,-152),(-100,-96))]
    # ---- the tall flue beside the storage shed; its shadow on the aerial gives the place and height ----
    M.beam((4552,-1545,0),(4552,-1545,900),28,28,w); M.beam((4552,-1545,900),(4552,-1545,926),33,33,"dark_metal")
