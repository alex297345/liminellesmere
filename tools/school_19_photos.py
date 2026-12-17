"""Three places rebuilt from the user's pictures (notes 121, 122, 123; the pictures are in reference/notes_2026-12-17). Runs after school_18."""
import numpy as np; from rooms import light
def build(M):
    annex(M); skillion(M); front(M)
def tools(M):
    E=M.ids; bx=lambda a,b,m,q=96:M.box(tuple(min(p) for p in zip(a,b)),tuple(max(p) for p in zip(a,b)),m,q)
    model=lambda e:str(e["entity_properties"].get("model","")).split("/")[-1][:-5] if e.type=="CMapEntity" else ""
    def find(lo,hi,pred=lambda ms:True):
        """map pieces lying wholly inside lo..hi whose textures pass pred"""
        out=[]
        for i,e in E.items():
            if e.type!="CMapMesh" or M.par[i].type=="CMapEntity": continue
            v=M.verts(e); a,b=v.min(0),v.max(0)
            if all(a[k]>=lo[k] and b[k]<=hi[k] for k in range(3)) and pred(" ".join(e["meshData"]["materials"])): out.append(i)
        return out
    return E,bx,model,find
def ramp_box(M,x0,x1,y0,y1,z0,z1,th,mats,q=128):
    """slab whose top runs from z0 at y0 to z1 at y1. th: thickness, or ("to",z) for a flat underside. mats: top, underside, ends in y, sides in x"""
    b0,b1=(th[1],th[1]) if isinstance(th,tuple) else (z0-th,z1-th); t,u,e,s=mats
    v=[(x0,y0,b0),(x1,y0,b0),(x1,y1,b1),(x0,y1,b1),(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)]; f=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]; m=[u,t,e,s,e,s]
    return M.poly(v,f,m,q)
# ======================================================================================================================
def annex(M):
    """note 121: the low flat-roofed building between the red porch and the gabled bump. From the porch going south: a narrow passage, an end wall with a red downpipe,
    an open alcove (blue painted wall, table, wire cage with lockers and a drum), black steps up to a half-glazed door, then a long white wall on a block base."""
    E,bx,model,find=tools(M); w,cr,c="white_paint","cream_panel","concrete_agg"; X0,X1=1824,2016; Y0,Y1,YE,YB=-1744,-2044,-2282,-2806; top=152
    # ---- the long white wall: the bump that was there, repainted, and its low flat-roofed start ----
    bump=find((1820,-2810,-5),(2020,-2278,180),lambda ms:"woodsiding" in ms or "cream_panel" in ms); assert len(bump)==1,bump; M.paint(bump[0],cr,160)
    bx((X0,YE,-4),(X1,Y1,top),cr,160)
    bx((X0-2.4,YB,-4),(X0,Y1+.4,15),"concrete_block",64)
    for y in range(YB+96,Y1,96): bx((X0-.7,y-.7,15),(X0,y+.7,176 if y<YE else top),w)                                      # sheet joints
    bx((X0-.7,YB,101.4),(X0,Y1,102.8),w)
    for y in(-2106,-2234,-2362,-2490,-2618,-2730):                                                                           # small high windows
        bx((X0-.5,y-19,107),(X0,y+19,141),"window_glass",64); [bx((X0-2,*a),(X0,*b),w,64) for a,b in(((y-22,104),(y+22,107)),((y-22,141),(y+22,144)),((y-22,107),(y-19,141)),((y+19,107),(y+22,141)))]
    for y in(-2150,-2400,-2650): bx((X0-3,y-8,3),(X0-2.4,y+8,11),"galvanised",32)                                           # vents in the base
    # ---- roof over the open part and the low start ----
    bx((X0-7,YE,top),(X1,Y0+6,top+6),"corrugated_grey",64); bx((X0-9,YE,top-5),(X0-7,Y0+8,top+9),w,64); bx((X0,Y1,top-2),(X1,Y0-8,top),"ceiling_white",128)
    M.beam((X0-9,Y0+9,top+3),(X1,Y0+9,top+3),7,8,"painted_red")                                                             # gutter along the passage side
    # ---- end wall with its red downpipe ----
    bx((X0,Y0-8,-4),(X1,Y0,top),cr,160); x=X0+20
    for a,b in(((x,Y0+9,top-1),(x,Y0+9,top-8)),((x,Y0+10,top-6),(x,Y0+3.4,top-18)),((x,Y0+3.4,top-16),(x,Y0+3.4,3))): M.beam(a,b,5,5,"painted_red",32)
    for z in(38,96): bx((x-5,Y0,z),(x+5,Y0+6.6,z+2.4),"painted_red",32)
    bx((x-7,Y0,-2),(x+7,Y0+10,3),c,32)
    # ---- passage: ribbed end with a red base and a high window ----
    bx((X1-3,Y0+.2,30),(X1,-1641,138),"cream_ribbed",64); bx((X1-4,Y0+.2,-4),(X1,-1641,30),"painted_red"); bx((X1-5,Y0+.2,138),(X1,-1641,142),w,64); bx((X1-1.4,Y0+6,142),(X1,-1647,166),"window_glass",64); bx((X1-5,Y0+.2,166),(X1,-1641,170),w,64)
    for y in(Y0+.2,-1694,-1645): bx((X1-4,y,142),(X1,y+4,166),w,64)
    # ---- floor, blue wall, partition ----
    bx((X0-5,Y1,-4),(X1,Y0-8,5),c,128); bx((X0,Y1,5),(X1,Y0-8,5.6),"lino_grey",128); bx((X0+1,Y0-9,8),(1892,Y0-8,146),"mural_blue",138)
    XC=1896; bx((XC,-1900,5),(X1,-1892,top-2),w,128); M.prop("cage_front",(XC,(Y0-8-1892)/2,5.6),0)["scales"]=(1.,1.,1.)
    M.prop("locker_steel",(2003,-1774,5.6),180); M.prop("locker_steel",(2003,-1814,5.6),180); M.prop("drum_steel",(1966,-1866,5.6),20); M.prop("box_stack",(1928,-1776,5.6),90)
    M.prop("table_folding_white",(1874,-1786,5.6),0); M.prop("stool_lab",(1846,-1770,5.6),40)
    bx((X0+2,-1912,5),(X0+6,-1908,top-2),w,32)                                                                              # the white pole that holds the roof edge
    # ---- black steps, landing, rails, door ----
    S=-1928; D=14; sx0=X0+12
    for k in range(4):
        h=5+(k+1)*6.75; y0_=S-k*D; y1_=S-(k+1)*D if k<3 else Y1; bx((sx0,y1_,5),(X1,y0_,h-1.2),"paving_dark",96); bx((sx0,y1_,h-1.2),(X1,y0_+1.2,h),"felt_black",64); bx((X0+4,y1_,5),(sx0,y0_,h+1.6),w,64)
    L=32; ya=S-3*D; xr=X0+8
    for y,z in((S-4,12),(ya-4,L),(Y1+4,L)): bx((xr-1.5,y-1.5,z-2),(xr+1.5,y+1.5,z+(40 if y<S-10 else 37)),w,32)
    for dz in(39,20): M.beam((xr,S-3,12+dz-2),(xr,ya-4,L+dz),3,3,w); M.beam((xr,ya-4,L+dz),(xr,Y1,L+dz),3,3,w)
    dx=1876; M.prop("door_single",(dx,Y1+1,L),90)
    for a,b in(((dx-33,L),(dx-29,top-2)),((dx+29,L),(dx+33,top-2)),((dx-33,L+112.5),(dx+33,top-2))): bx((a[0],Y1,a[1]),(b[0],Y1+6,b[1]),w,64)
    bx((1950,Y1,112),(1962,Y1+5,120),"laminate_white",32); bx((X1-5,-1986,116),(X1,-1974,126),"galvanised",32)               # lamp and meter box
    light(M,(1920,-1836,140),130); light(M,(1920,-1976,142),190)
# ======================================================================================================================
def skillion(M):
    """note 122: the two blocks by the hall had flat tops. The picture shows the near one under a single steep slope that climbs to a tall red-edged corner, and the far one
    under a lower roof falling the other way; the aerial agrees (the tall edge throws a shadow across the second roof)."""
    E,bx,model,find=tools(M); cr,w,red,rf="cream_panel","white_paint","painted_red","cream_ribbed"
    P=find((-1925,-2310,135),(-1180,-1395,153)); assert len(P)==6,P; M.remove(*P)                                            # the parapets
    for i in find((-1925,-2310,126),(-1180,-1395,138),lambda ms:"white_paint" in ms): [M.paint(i,cr,160,normal=n,maybe=True) for n in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))]      # edge of the ceiling slab showed as a pale band
    A=(-1828,-1184,-2304,-1856,144,266); B=(-1920,-1184,-1856,-1400,212,149)                                                 # x0 x1 y0 y1 height at y0, at y1
    ramp_box(M,*A,("to",136),(rf,cr,cr,cr),160); ramp_box(M,*B,("to",136),(rf,cr,cr,cr),160)
    def roof(x0,x1,y0,y1,z0,z1,o0,o1,ox=12):
        s=(z1-z0)/(y1-y0); a,b=y0-o0,y1+o1; h=lambda y:z0+s*(y-y0)+5
        ramp_box(M,x0-ox,x1+ox,a,b,h(a),h(b),5,(rf,cr,w,w),64)
        for x in(x0-ox-2.5,x1+ox): ramp_box(M,x,x+2.5,a,b,h(a)+2,h(b)+2,12,(w,w,w,w),64)                                     # white barge boards
        return h
    hA=roof(*A,6,16); hB=roof(*B,-.5,10)
    bx((A[0]-12,A[3]+16,hA(A[3]+16)-11),(A[1]+12,A[3]+18.5,hA(A[3]+16)+2),w,64)                                              # fascia on the tall edge
    bx((B[0]-12,B[3]+10,hB(B[3]+10)-9),(B[1]+12,B[3]+16,hB(B[3]+10)-1),red,64)                                               # gutter on the low edge
    for y0,y1,z in((-1864,-1856,264),(-1408,-1400,148)): bx((-1184,y0,0),(-1181,y1,z),red,64)                                # red corner trims
    M.beam((-1178,-1411,148),(-1178,-1411,2),4.5,4.5,red,32); bx((-1184,-1415,60),(-1176,-1407,62.4),red,32)
    for y in range(-2240,-1400,64):                                                                                          # sheet joints on the street face
        t=A[4]+(A[5]-A[4])*(y-A[2])/(A[3]-A[2]) if y<-1856 else B[4]+(B[5]-B[4])*(y-B[2])/(B[3]-B[2])
        if abs(y+1856)>12: bx((-1184,y-.7,130),(-1183.4,y+.7,t-8),w)
    # garden along the front: kerb, a broad low tree, clipped shrubs, tussocks (as in the picture)
    gx0,gx1,gy0,gy1=-1184,-1100,-2290,-1392
    bx((gx0,gy0,-4),(gx1,gy1,3),"woodchip",80); bx((gx1,gy0-7,-4),(gx1+7,gy1+7,8),"concrete_agg",96); bx((gx0,gy0-7,-4),(gx1,gy0,8),"concrete_agg",96); bx((gx0,gy1,-4),(gx1,gy1+7,8),"concrete_agg",96)
    P=lambda n,x,y,r=0,k=1.:M.prop(n,(x,y,3),r).__setitem__("scales",(k,k,k))
    P("planter_tree",-1132,-1650,30,1.3); P("shrub_yellow",-1136,-1900,10); P("plant_grass_gold",-1130,-1832,60); P("shrub_viburnum",-1136,-1772,0); P("shrub_green",-1138,-1560,40)
    for k,y in enumerate((-1512,-1466,-1424)): P("plant_tussock",-1134,y,k*70)
    P("plant_tussock",-1130,-1960,20); P("bush_clipped",-1138,-2030,0); P("shrub_yellow",-1136,-2110,80); P("plant_grass_gold",-1130,-2180,0); P("shrub_green",-1138,-2244,120)
# ======================================================================================================================
def front(M):
    """note 123: the corner by the front path. A site map board in a timber-edged bed with a block wall behind it and a blue bin at its end; the building beside it has a plain
    sheeted gable end with one window; concrete runs right up to its red base."""
    E,bx,model,find=tools(M); c,w,red,cr="concrete_agg","white_paint","painted_red","cream_panel"
    # ---- the old bed ----
    old=[i for i in find((1560,-5552,-5),(1950,-5438,40)) if not any(k in " ".join(E[i]["meshData"]["materials"]) for k in("paving_dark","dark_metal"))]; assert len(old)==6,old; M.remove(*old)
    M.remove(*[i for i,e in list(E.items()) if model(e).startswith("shrub_") and 1580<e["origin"][0]<1920 and -5540<e["origin"][1]<-5460])
    # ---- concrete in place of the bark beside the gable ----
    bark=find((1435,-5645,-5),(1565,-5220,4)); assert len(bark)==2,bark; M.remove(*bark); bx((1398,-5640,-4),(1566,-5218,1.6),c,128); [bx((1398,y,1.6),(1566,y+2,1.9),"dark_metal",64) for y in(-5560,-5400)]
    bx((1566,-5552,-4),(1948,-5436,1.1),c,128)
    # ---- the new bed: timber edge, block wall at the back, roses, board, bin ----
    x0,x1,y0,y1=1592,1850,-5576,-5408
    bx((x0+6,y0+6,-3),(x1-6,y1-8,6),"woodchip",80)
    for a,b in(((x0,y0),(x1,y0)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1-8))): M.beam((*a,5),(*b,5),9,12,"timber_green",64)
    bx((x0+60,y1-8,-4),(x1+4,y1,40),"concrete_block",64); bx((x0+58,y1-9.5,40),(x1+5.5,y1+1.5,43.5),c,64); bx((x0,y1-8,-4),(x0+60,y1,12),"timber_green",64)
    M.prop("sign_map",(1682,-5540,4),282)
    for k,(x,y,r) in enumerate(((1620,-5470,0),(1664,-5486,70),(1716,-5462,140),(1760,-5500,30),(1800,-5462,200),(1826,-5510,90))): M.prop("plant_redflower" if k%3==1 else "shrub_green",(x,y,6),r)["scales"]=(.34,.34,.34) if k%3!=1 else (1.1,1.1,1.1)
    M.prop("bin_blue",(1876,-5418,1),90)
    for k in range(6): bx((x0+8+k*36,y0-31,.9),(x0+42+k*36,y0-7,2),"cream_panel" if k%2 else "concrete_agg",48)          # pale pavers along the front
    bx((x0+226,y0-42,.9),(x0+268,y0-12,2.3),"galvanised",24); [bx((x0+228,y0-40+k*4.6,2.3),(x0+266,y0-38.4+k*4.6,2.7),"dark_metal",24) for k in range(6)]
    # ---- gable end of the staff room block: flat sheets, one window, white barge boards, no posts or fascia ----
    Y0,Y1=-5728,-5344; gone=[i for i,e in list(E.items()) if abs(e["origin"][0]-1376)<3 and ((model(e) in("open_bay_a","open_bay_b","open_bay_plain") and Y0<e["origin"][1]<Y1 and round(e["angles"][1])%360==0) or (model(e)=="wall_post" and round(e["angles"][1])%360==0 and -5730<e["origin"][1]<-5500))]
    assert len(gone)==4,[model(E[i]) for i in gone]; M.remove(*gone); glass=find((1368,Y0,80),(1380,Y1,168),lambda ms:"glass_clear" in ms); assert glass; M.remove(*glass)
    a,b=-5478,-5388; F=1382
    for lo,hi in(((Y0-5,30),(a,177)),((b,30),(Y1,177)),((a,30),(b,84)),((a,134),(b,177))): bx((1371.5,lo[0],lo[1]),(F,hi[0],hi[1]),cr,160)
    bx((1372.6,a,84),(1373.8,b,134),"glass_clear",64)
    for lo,hi in(((a-3,81),(b+3,85)),((a-3,133),(b+3,137)),((a-3,85),(a+1,133)),((b-1,85),(b+3,133)),(((a+b)/2-1.5,85),((a+b)/2+1.5,133))): bx((1372,*lo),(F+2,*hi),w,64)
    bx((1371,Y0-5,-4),(F+1,Y1,30),red); [bx((F+1,Y0-5,z),(F+1.5,Y1,z+1),"dark_metal",64) for z in(9,19)]
    for y in range(Y0+48,Y1,64):
        if a-4<y<b+4: bx((F,y-1,30),(F+1,y+1,81),w); bx((F,y-1,137),(F+1,y+1,177),w)
        else: bx((F,y-1,30),(F+1,y+1,177),w)
    rf=next(i for i,e in E.items() if e.type=="CMapMesh" and (lambda v:abs(v.min(0)[0]+608)<2 and abs(v.max(0)[0]-1394)<2 and v.max(0)[2]>260)(M.verts(e))); M.paint(rf,cr,160,normal=(1,0,0),maybe=True)
    M.remove(*[i for i in find((1388,-5820,165),(1400,-5155,190),lambda ms:"painted_red" in ms)]); v=M.verts(E[rf]); e=v[v[:,0]>1392]; ym=e[e[:,2].argmax()]
    for y in(-5816,-5160): s=1 if y<ym[1] else -1; z0=e[np.abs(e[:,1]-y)<3][:,2].max(); M.beam((1396,y,z0+1),(1396,float(ym[1])+s*2.5,float(ym[2])+1),4,12,w)
    M.count("gable end rebuilt")
