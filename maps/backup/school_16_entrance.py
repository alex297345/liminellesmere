"""The way in beside the blue sign wall, from the user's street view picture (reference/streetview/entrance_user_2026.jpg). Camera about (-1775,-7430), looking along +y."""
def build(M):
    E=M.ids; c,w,b="concrete_agg","white_paint","paint_schoolblue"; P=lambda n,x,y,yaw=0,z=0,k=1.:M.prop(n,(x,y,z),yaw).__setitem__("scales",(k,k,k))
    # concrete path from the footpath to the covered walk behind reception
    M.slab([(-1866,-6985),(-1724,-6985),(-1724,-6300),(-1690,-5900),(-1690,-4250),(-1800,-4250),(-1800,-5900),(-1866,-6300)],-4,2,c,128)
    for y in range(-6800,-4300,180): x0,x1=(-1866,-1724) if y<-6300 else (-1800,-1690); M.box((x0,y,1),(x1,y+2,2.4),"dark_metal",64)          # joints in the concrete
    M.remove(*[i for i,e in list(E.items()) if e.type=="CMapMesh" and (lambda v:abs(v.min(0)[0]+1854)<2 and abs(v.min(0)[1]+6976)<2 and v.max(0)[2]<50)(M.verts(e))])     # the rail post that stood in the path
    # white barrier arm with its brace, hinged on the end pier of the blue wall
    M.box((-1871,-6872,0),(-1864,-6865,52),w,64); M.beam((-1868,-6868,48),(-1742,-6868,46),6,7,w); M.beam((-1866,-6868,6),(-1760,-6868,44),4,5,w); M.box((-1746,-6871,42),(-1738,-6865,52),w,64)
    # planting behind the wall: hedge along the path, pink shrub, the many-stemmed tree
    for k in range(3): P("hedge_block",-1916,-6640+k*112,0)
    P("shrub_pink",-2010,-6640,20,0,1.15); P("shrub_pink",-2080,-6600,130,0,.95); P("planter_tree",-1990,-6520,40,0,1.5); P("shrub_green",-1960,-6330,60)
    M.box((-2110,-6700,-4),(-1870,-6260,1.6),"woodchip",80)
    # raised garden along the corner of reception
    x0,x1,y0,y1=-1672,-1506,-5960,-4700
    for a,b_ in(((x0,y0,-4),(x0+10,y1,34)),((x0+10,y0,-4),(x1,y0+10,34)),((x0+10,y1-10,-4),(x1,y1,34))): M.box(a,b_,c,96)
    M.box((x0+10,y0+10,-4),(x1,y1-10,27),"woodchip",80); M.beam((-1650,-5985,8),(-1560,-6000,8),16,16,"timber_grey")
    for k,(n,y,x) in enumerate((("plant_flax_big",-5890,-1560),("shrub_green",-5800,-1600),("shrub_pink",-5690,-1590),("plant_tussock",-5590,-1620),("shrub_green",-5470,-1585),("plant_flax_big",-5350,-1590),("bush_clipped",-5230,-1580),("plant_redflower",-5140,-1620),("shrub_green",-5010,-1590),("plant_tussock",-4900,-1620),("plant_flax_big",-4800,-1580))): P(n,x,y,k*47,27)
    P("plant_tussock",-1600,-6010,30); P("plant_tussock",-1540,-6030,100); P("plant_flax_big",-1530,-5985+0,10) if 0 else None
    # second blue sign at the far end of the car park, facing the street
    P("sign_board_college",-3070,-4420,270)
