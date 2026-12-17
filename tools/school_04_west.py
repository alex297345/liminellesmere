"""Area 4: things the aerial photo shows that the map did not have: playground, cricket nets, two classroom buildings, storage shed, sheds."""
from school_00_align import P; from school_03_north import wall, rail
def rect(X0,X1,Y0,Y1): a,b=P(X1,Y0),P(X0,Y1); return a[0],b[0],a[1],b[1]
def block(M,x0,x1,y0,y1,axis,n,doors=()):
    """single-storey classroom block with a gable roof; axis is the long direction"""
    M.box((x0+6,y0+6,-4),(x1-6,y1-6,30),"painted_red",128); M.box((x0,y0,30),(x1,y1,176),"cream_panel",160)
    if axis=="x": c=(y0+y1)/2; v=[(X,Y,Z) for X in(x0-10,x1+10) for Y,Z in((y0-22,176),(y1+22,176),(y1+22,184),(c,236),(y0-22,184))]
    else: c=(x0+x1)/2; v=[(X,Y,Z) for Y in(y1+10,y0-10) for X,Z in((x0-22,176),(x1+22,176),(x1+22,184),(c,236),(x0-22,184))]
    f=[[4,3,2,1,0],[5,6,7,8,9]]+[[i,(i+1)%5,5+(i+1)%5,5+i] for i in range(5)]; m=["cream_panel","cream_panel","cream_panel","white_paint","cream_ribbed","cream_ribbed","white_paint"]
    try: M.poly(v,f,m,64)
    except AssertionError: M.poly(v,[q[::-1] for q in f],m,64)
    sp={k:"wall_bay_door" for k in doors}; b="wall_bay_151_ribbed"
    if axis=="x": wall(M,x0,x1,y0,270,n,151,{**sp}); wall(M,x0,x1,y1,90,n,151,{1:b,n-2:b})
    else: wall(M,y0,y1,x0,180,n,151,{**sp},"y"); wall(M,y0,y1,x1,0,n,151,{1:b,n-2:b},"y")
    for k in doors:
        s=((x1-x0) if axis=="x" else (y1-y0))/n; t=(x0 if axis=="x" else y0)+(k+.5)*s
        for q,h in((62,32),(76,22),(90,11)): M.box(*(((t-60,y0-14-q,0),(t+60,y0-14,h)) if axis=="x" else ((x0-14-q,t-60,0),(x0-14,t+60,h))),"concrete_agg",128)
def build(M):
    # ---- playground ----
    o=[P(*q) for q in((1218,1968),(1392,1968),(1418,1990),(1418,2064),(1395,2088),(1218,2088))]; M.slab(o,-4,3,"woodchip",80)
    for a,b in zip(o,o[1:]+o[:1]): M.beam((*a,5),(*b,5),8,14,"timber_brown")
    x,y=P(1247,2012); M.box((x-9,y-64,0),(x+9,y+64,150),"white_paint"); M.box((x-40,y-60,0),(x-9,y+60,110),"plastic_dark")                                       # climbing wall with its steps
    g="galvanised"; x0,x1,y0,y1=rect(1283,1360,1998,2058)
    for yy in(y0,y1):
        for k in range(5): xx=x0+(x1-x0)*k/4; M.beam((xx,yy,0),(xx,yy,118),5,5,"timber_grey")
        M.beam((x0,yy,116),(x1,yy,116),4,4,g)
    for k in range(1,12): xx=x0+(x1-x0)*k/24; M.beam((xx,y0,112),(xx,y1,112),2.4,2.4,g)                                                                              # monkey bars
    for k in(2,3): xx=x0+(x1-x0)*k/4+20; M.beam((xx,y0,62),(xx,y1,62),3,3,g)
    for k in range(4): xx=x0+(x1-x0)*(.6+.1*k); yy=y1+46; M.beam((xx,yy,0),(xx,yy,36+12*k),5,5,"timber_grey")
    M.box((x0+20,y1+20,20),(x0+170,y1+56,24),"timber_grey",64); [M.beam((x0+q,y1+38,0),(x0+q,y1+38,20),6,6,"timber_grey") for q in(34,156)]
    # ---- cricket nets: four lanes ----
    x0,x1,y0,y1=rect(1212,1362,2102,2247); M.box((x0,y0,-4),(x1,y1,.9),"grass_lawn",256)
    for k in range(5):
        xx=x0+(x1-x0)*k/4
        for j in range(int((y1-y0)/120)): M.prop("chainlink_120",(xx,y0+60+120*j,0))
        M.beam((xx,y0,158),(xx,y1,158),2.6,2.6,g); M.beam((xx,y1,0),(xx,y1,159),3.4,3.4,g)
    for j in range(8): yy=y0+(y1-y0)*j/7; M.beam((x0,yy,158),(x1,yy,158),2.6,2.6,g)
    for k in range(4):
        c=x0+(x1-x0)*(k+.5)/4; M.box((c-44,y0+30,0),(c+44,y1-40,2),"plastic_green",128); M.prop("chainlink_120",(c-50,y0,0),90); M.prop("chainlink_120",(c+50,y0,0),90)
    # ---- buildings (2882 and 2887 were the user's foundation slabs for these) ----
    M.remove(2882,2887)
    a=rect(378,463,1405,1735); block(M,a[0]+16,a[1]-16,a[2]+10,a[3]-10,"y",12,(3,8))
    a=rect(378,594,505,602); block(M,a[0]+10,a[1]-10,a[2]+16,a[3]-16,"x",8,(2,)); a=rect(275,376,560,648); block(M,a[0]+10,a[1]-10,a[2]+16,a[3]-16,"x",4,(1,))
    x0,x1,y0,y1=rect(246,362,1000,1178); M.prism([(x0,-4),(x1,-4),(x1,236),(x0,292)],y0,y1,["asphalt","cream_ribbed","cream_ribbed","cream_ribbed"],"cream_ribbed",64)           # storage shed
    for k in(0,1): yy=y0+(y1-y0)*(.2+.4*k); M.box((x0-4,yy,0),(x0+1,yy+170,170),"galvanised",64)
    for r,h,m in((rect(464,552,1237,1306),150,"roof_yellow"),(rect(258,394,1306,1376),150,"painted_red")):
        x0,x1,y0,y1=r; M.box((x0+10,y0+10,-4),(x1-10,y1-10,h),"cream_ribbed",64); M.box((x0,y0,h),(x1,y1,h+12),m,128); M.box(((x0+x1)/2-60,y1-11,0),((x0+x1)/2+60,y1-8,112),"galvanised",64)
    # ---- the big tree between block and courts, and the row beyond them ----
    M.prop("tree_big",(*P(500,1752),0),70)
    for k,X in enumerate((285,410,505,565,650,720,810,860)): M.prop("tree_conifer" if k%3 else "tree_big",(*P(X,2232+6*(k%2)),0),k*50)
