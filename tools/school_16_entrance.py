"""The way in beside the blue sign wall, from the user's street view picture (reference/streetview/entrance_user_2026.jpg). Camera about (-1775,-7430), looking along +y."""
def build(M):
    E=M.ids; c,w,b="concrete_agg","white_paint","paint_schoolblue"; P=lambda n,x,y,yaw=0,z=0,k=1.:M.prop(n,(x,y,z),yaw).__setitem__("scales",(k,k,k))
    # concrete path from the footpath to the ramp at reception's west doors. It stops there (note 99: no path further north)
    M.slab([(-1866,-6985),(-1724,-6985),(-1724,-6300),(-1690,-5900),(-1690,-5214),(-1800,-5214),(-1800,-5900),(-1866,-6300)],-4,2,c,128)
    for y in range(-6800,-5540,180): x0,x1=(-1866,-1724) if y<-6300 else (-1800,-1690); M.box((x0,y,1),(x1,y+2,2.4),"dark_metal",64)          # joints in the concrete
    M.remove(*[i for i,e in list(E.items()) if e.type=="CMapMesh" and (lambda v:abs(v.min(0)[0]+1854)<2 and abs(v.min(0)[1]+6976)<2 and v.max(0)[2]<50)(M.verts(e))])     # the rail post that stood in the path
    # white barrier arm with its brace, hinged on the end pier of the blue wall
    M.box((-1871,-6872,0),(-1864,-6865,52),w,64); M.beam((-1868,-6868,48),(-1742,-6868,46),6,7,w); M.beam((-1866,-6868,6),(-1760,-6868,44),4,5,w); M.box((-1746,-6871,42),(-1738,-6865,52),w,64)
    # planting behind the wall: hedge along the path, pink shrub, the many-stemmed tree
    for k in range(3): P("hedge_block",-1916,-6640+k*112,0)
    P("shrub_pink",-2010,-6640,20,0,1.15); P("shrub_pink",-2080,-6600,130,0,.95); P("planter_tree",-1990,-6520,40,0,1.5); P("shrub_green",-1960,-6330,60)
    M.box((-2110,-6700,-4),(-1870,-6260,1.6),"woodchip",80)
    # raised garden along the corner of reception
    x0,x1=-1672,-1506
    for y0,y1 in((-5960,-5352),(-5204,-4700)):                                        # in two parts: the ramp to the west doors passes between them
        for a,b_ in(((x0,y0,-4),(x0+10,y1,34)),((x0+10,y0,-4),(x1,y0+10,34)),((x0+10,y1-10,-4),(x1,y1,34))): M.box(a,b_,c,96)
        M.box((x0+10,y0+10,-4),(x1,y1-10,27),"woodchip",80)
    ramp(M); M.beam((-1650,-5985,8),(-1560,-6000,8),16,16,"timber_grey")
    for k,(n,y,x) in enumerate((("plant_flax_big",-5890,-1560),("shrub_green",-5800,-1600),("shrub_pink",-5690,-1590),("plant_tussock",-5590,-1620),("shrub_green",-5470,-1585),("plant_redflower",-5140,-1620),("shrub_green",-5010,-1590),("plant_tussock",-4900,-1620),("plant_flax_big",-4800,-1580))): P(n,x,y,k*47,27)
    P("plant_tussock",-1600,-6010,30); P("plant_tussock",-1540,-6030,100); P("plant_flax_big",-1530,-5985+0,10) if 0 else None
    # second blue sign at the far end of the car park, facing the street
    P("sign_board_college",-3070,-4420,270)

def ramp(M):
    """note 98: from reception's west double doors (x -1500, y -5278, floor 32) a landing, a ramp west down to a corner landing, then a ramp south onto the path;
    white rails, and a red-posted flat canopy over the door as in the street view picture"""
    c,w,red="concrete_agg","white_paint","painted_red"; ya,yb=-5340,-5216
    def wedge(x0,x1,y0,y1,h):
        """block with a sloping top; h(x,y) is the height of the top at a corner"""
        P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; v=[(*p,-4) for p in P]+[(*p,h(*p)) for p in P]; f=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
        try: M.poly(v,f,[c]*6,128)
        except AssertionError: M.poly(v,[x[::-1] for x in f],[c]*6,128)
    M.box((-1560,ya,-4),(-1503,yb,32),c,128); wedge(-1690,-1560,ya,yb,lambda x,y:18+14*(x+1690)/130)                # landing at the doors, ramp west (1 in 9)
    M.box((-1800,ya,-4),(-1690,yb,18),c,128); wedge(-1800,-1690,-5520,ya,lambda x,y:2+16*(y+5520)/180)              # corner landing, ramp south (1 in 11)
    def rail(a,b):
        n=max(1,round(((b[0]-a[0])**2+(b[1]-a[1])**2)**.5/78)); Q=[tuple(a[k]+(b[k]-a[k])*j/n for k in range(3)) for j in range(n+1)]
        for x,y,z in Q: M.box((x-2,y-2,z-2),(x+2,y+2,z+42),w,64)
        for h in(22,40): M.beam((a[0],a[1],a[2]+h),(b[0],b[1],b[2]+h),3,5,w)
    rail((-1798,-5520,2),(-1798,ya,18)); rail((-1798,ya,18),(-1798,yb+2,18)); rail((-1798,yb+2,18),(-1690,yb+2,18)); rail((-1690,yb+2,18),(-1560,yb+2,32)); rail((-1560,yb+2,32),(-1508,yb+2,32))
    rail((-1692,-5520,2),(-1692,ya-2,18)); rail((-1692,ya-2,18),(-1560,ya-2,32)); rail((-1560,ya-2,32),(-1508,ya-2,32))
    X0,X1,Y0,Y1=-1700,-1500,ya-12,yb+12                                                                              # canopy
    M.box((X0-8,Y0-4,143),(X1,Y1+4,149),"corrugated_grey",64)
    for a,b_ in(((X0-8,Y0-4,134),(X1,Y0+1,151)),((X0-8,Y1-1,134),(X1,Y1+4,151)),((X0-8,Y0-4,134),(X0-3,Y1+4,151))): M.box(a,b_,red,64)
    for x in(X0,-1604,-1512):
        for y in(Y0,Y1-6): M.box((x,y,0),(x+6,y+6,143),red,64)
