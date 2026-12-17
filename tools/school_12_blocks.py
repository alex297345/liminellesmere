"""Interiors, part 2: every stand-alone classroom block. The video never goes inside these, so layouts are guesses in the same style."""
from rooms import Wing, light, furnish, part, lengthwise, sweep, hang
def build(M):
    E=M.ids; mesh=lambda i:i in E and E[i].type=="CMapMesh"; cb,cc,lt="carpet_brown","carpet_charcoal","lino_terracotta"
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def inside(x0,x1,y0,y1,z0,z1): return [i for i in list(E) if mesh(i) and (lambda a,b:a[0]>x0 and b[0]<x1 and a[1]>y0 and b[1]<y1 and a[2]>z0 and b[2]<z1)(*box_of(i))]
    def big(L,n=20000): return [i for i in L if (lambda a,b:(b-a)[0]*(b-a)[1]>n and (b-a)[2]>30)(*box_of(i))]
    def clear(pred): M.remove(*[i for i,e in list(E.items()) if e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).startswith("models/shared/wall_bay") and pred(*e["origin"][:2])])
    def wing(f,W,yaw,s0,s1,front,back,rooms,fascia="cream_panel",shell=True,**k):
        """rooms: (first section, last section+1, floor, style, board end, doorway to next room or None)"""
        q=Wing(M,f,W,yaw,**k); n=len(front); p=(s1-s0)/n; X=lambda j:s0+j*p; q.roof(s0,s1,fascia); [q.box(a,b,0,W,30,176,"cream_panel",160) for a,b in((s0,s0+8),(s1-8,s1))]; q.side(s0,s1,front); q.side(s0,s1,back,True); cuts=[r[0] for r in rooms[1:]]
        fy=front.index("foyer") if "foyer" in front else None
        for r,c in zip(rooms,cuts):
            if fy is not None and c==fy+1: part(q,X(c),146,W-6,[sum(r[5])/2] if r[5] and r[5][0]>180 else [])          # the rooms meet behind the foyer
            else: q.partition(X(c),door=r[5])
        if fy is not None:
            a,b=X(fy),X(fy+2); part(q,a,6,146,[80],swing=-1); part(q,b,6,146,[80],swing=1); lengthwise(q,146,a,b); M.remove(*[i for i,e in list(E.items()) if e.type=="CMapEntity" and "wall_post" in str(e["entity_properties"].get("model","")) and abs(e["origin"][0]-q.f(X(fy+1),0)[0])<8 and abs(e["origin"][1]-q.f(X(fy+1),0)[1])<8])
        q.frames([X(j) for j in range(1,n) if j not in cuts],(s0+8,s1-8))
        for i,(a,b,fl,st,nr,_) in enumerate(rooms):
            A=X(a)+(4 if a else 8); B=X(b)-(4 if b<n else 8); q.box(A,B,6,W-6,30,32.7,fl,96); furnish(q,A,B,st,int(abs(s0))%97+i*7+3,nr,[X(j+.5) for j in range(a,b) if front[j]=="door"])
        for j in range(n):
            for t in(W*.28,W*.72): q.prop("light_trough",X(j+.5),t,q.ceil(t)-1,0)
            if j%2==0: light(M,(*q.f(min(X(j+1)+(46 if j+1 in cuts else 0),s1-60),W/2),150))
        if fy is not None:
            P=[q.f(X(fy)-70,0),q.f(X(fy+2)+70,168)]; sweep(M,min(P[0][0],P[1][0]),max(P[0][0],P[1][0]),min(P[0][1],P[1][1]),max(P[0][1],P[1][1])); q.box(X(fy)+4,X(fy+2)-4,6,142,32.7,33,lt,96); q.box(X(fy+1)-60,X(fy+1)+60,140.6,142,66,126,"felt_blue",96); q.box(X(fy+1)-50,X(fy+1)+46,139.8,140.6,74,118,"posters",96); q.prop("bin_blue",X(fy)+26,122,33,0); light(M,(*q.f(X(fy+1)+50,76),150),420)
        return q
    # ======== south block on the asphalt court ========
    M.remove(7506,7507); clear(lambda x,y:(abs(y-676)<2 or abs(y-132)<2) and 2042<x<3636)
    # note 97: the same layout as the north block across the court. Porch door and small foyer on the far side (y 132), a classroom each side of it,
    # and two offices in the end where the north block has its toilets. The court side keeps its door, which now leads into the offices.
    q=wing(lambda s,t:(s,132+t),544,270,2042,3636,["half_l","win_b","win_a","win_b","door","half_l","win_a","win_b","win_a","rib"],["half_l","win_a","=wall_bay_glassdoor_r","win_b","win_a","half_r","win_b","=wall_bay_glassdoor_l","door","rib"],
        ((0,8,cc,"none",1,None),(8,10,cb,"none",1,None)),"painted_red")
    p_=(3636-2042)/10; sm=2042+4.5*p_; x8=2042+8*p_
    part(q,sm,146,538); part(q,sm-157,6,146,[80],swing=-1); part(q,sm+157,6,146,[80],swing=1); lengthwise(q,146,sm-157,sm+157)
    furnish(q,2050,sm-4,"groups",37,-1,(sm-157,)); furnish(q,sm+4,x8-4,"rows",51,1,(sm+157,)); sweep(M,sm-228,sm+228,132,292)
    q.box(sm-153,sm+153,6,142,32.7,33,lt,128); light(M,(*q.f(sm+60,76),150),300)
    lengthwise(q,254,x8+4,3628,[x8+p_],swing=1); light(M,(*q.f(x8+p_,128),150),300); O=lambda n,s,t,g=0,z=None:q.prop(n,s,t,z,g)
    for t0 in(40,300):                                                                 # two offices: desk, chairs, filing, shelves
        O("desk_teacher",x8+p_+70,t0+70,q.spin0); O("chair_office_swivel",x8+p_+104,t0+70,-20); O("computer_flat",x8+p_+68,t0+56,q.spin0,q.floor+38); O("cabinet_filing",3606,t0+20,q.spin0); O("cabinet_filing",3606,t0+68,q.spin0); O("bookcase_low",x8+70,t0+10 if t0<200 else t0+200,0 if t0<200 else 180); O("chair_library",x8+p_-10,t0+70,q.spin0+180)
    # ======== the two blocks by the hall and courts ========
    for lo,up,rf,x0,x1,F,front,rooms in((9151,9152,9153,-2143,-549,2261,["win_a","win_b","win_a","win_b","foyer","-","win_a","win_b","rib","win_b"],((0,5,cb,"rows",-1,(40,106)),(5,10,cc,"groups",1,None))),
                                         (9179,9180,9181,271,1865,2255,["rib","win_b","win_a","win_b","foyer","-","win_a","win_b","win_a","win_b"],((0,5,cc,"computers",-1,(440,506)),(5,10,cb,"empty",1,None)))):
        M.remove(up,rf); clear(lambda x,y:(abs(y-F)<2 or abs(y-F-544)<2) and x0<x<x1)
        wing(lambda s,t,F=F:(s,F+t),544,270,x0,x1,front,["win_b","win_a","rib","win_a","win_b","win_a","win_b","rib","win_b","win_a"],rooms)
    for e in E.values():                                                               # front doors of these two foyers swing inwards: outwards they block the narrow landing
        if e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).endswith("/room_doors.vmdl") and 2240<e["origin"][1]<2290 and -2143<e["origin"][0]<1865: a=e["angles"]; e["angles"]=(a[0],(a[1]+180)%360,a[2]); M.count("foyer doors turned inwards")
    for x0,x1,dx in((676,1240,239),(-1386,-860,-79)):                                  # steps and ramp line up with the new doors
        L=[i for i,e in list(E.items()) if (mesh(i) and (lambda a,b:a[0]>x0 and b[0]<x1 and a[1]>2150 and b[1]<2252 and b[2]>3)(*box_of(i))) or (e.type=="CMapEntity" and x0<e["origin"][0]<x1 and 2150<e["origin"][1]<2250 and str(e["entity_properties"].get("model","")).startswith("models/shared/wheelie"))]; M.move(L,dx,0)
    # ======== reception block beside the car park, entered from the covered link ========
    x0,x1,y0,y1=-1500,-930,-5700,-4350; M.remove(*big(inside(x0-30,x1+30,y0-20,y1+20,28,260))); clear(lambda x,y:(abs(x-x0)<2 or abs(x-x1)<2) and y0<y<y1)
    r=wing(lambda s,t:(-930-t,s),570,0,y0,y1,["win_a","win_b","door","win_b","win_a","rib","win_b","win_a"],["win_a","win_b","door","win_b","win_a","win_b","win_a","win_b"],((0,8,cb,"none",1,None),),"painted_red",ridge=252,over=16,bays="open_bay166"); reception(M,r)       # third section of the car park side: double doors into the foyer (note 98)
    # ======== the long classroom facing the driveway, entered from the covered link behind it ========
    x0,x1,y0,y1=3234,4474,-4839,-4305; M.remove(*big(inside(x0-20,x1+20,y0-30,y1+30,28,240))); clear(lambda x,y:(abs(y-y0)<2 or abs(y-y1)<2) and x0<x<x1)
    wing(lambda s,t:(s,y0+t),534,270,x0,x1,["half_r","half_r","half_r","half_r","rib","half_l","win_a","win_b"],["door","rib","win_b","win_a","win_b","win_a","rib","win_a"],((0,4,cc,"rows",1,(40,106)),(4,8,lt,"art",1,None)))
    for k in range(3): M.box((3251,y1+14,0 if k else -2),(3371,y1+52-13*k,11*(k+1)-1),"concrete_agg",128)
def reception(M,q):
    """notes 81 to 95. s is y, t runs from the door side (x -930) to the car park side (x -1500)"""
    P=lambda n,s,t,g=0,z=None:q.prop(n,s,t,z,g); sp=q.spin0; a0,a1=-5692,-4358
    q.partition(-5381,door=None) if 0 else None
    # reception desk between two offices, facing the foyer
    part(q,-5381,6,190); part(q,-5381,380,564); lengthwise(q,190,a0,-5385,[-5450],swing=-1); lengthwise(q,380,a0,-5385,[-5450],swing=1)
    for s0,s1,z0,z1,m in((-5387,-5375,30,74,"wood_orange"),(-5396,-5366,74,78,"laminate_brown")): q.box(s0,s1,194,320,z0,z1,m,64)
    P("desk_teacher",-5450,250,sp+180); P("chair_office_swivel",-5486,250,20); P("computer_flat",-5452,236,sp+180,q.floor+38); P("cabinet_filing",-5670,214,sp); P("cabinet_filing",-5670,262,sp); P("bookcase_low",-5676,330,sp); e=M.prop("sign_reception",(*q.f(-5372,285),150),sp+q.yaw0)
    for t0,t1,k in((6,186,0),(384,564,1)):
        m=(t0+t1)/2; P("desk_teacher",-5600,m,sp); P("chair_office_swivel",-5634,m,-20); P("computer_flat",-5598,m-14,sp,q.floor+38); P("cabinet_filing",-5672,t0+26,sp); P("chair_library",-5540,m,sp+180); P("bookcase_low",-5430,t1-20 if k else t0+20,180 if not k else 0)
    # foyer: seats and a noticeboard
    for t in(390,440,490): P("chair_library",-5222,t,sp+180)
    P("couch_small",-5100,540,0); P("armchair_lobby",-5180,530,20); P("table_reading",-5130,470,90); P("bin_small",-5360,560,0); q.box(-5060,-5029,400,520,70,126,"felt_blue",96) if 0 else None
    # hallway to the far end with rooms on both sides
    part(q,-5204,6,236); lengthwise(q,236,-5204,a1,[-4862,-4530]); lengthwise(q,330,-5204,a1,[-4862,-4530],swing=2); part(q,-5025,6,232); part(q,-5025,334,564); part(q,-4700,6,232); part(q,-4700,334,564)
    hang(q,-4862,236,0,2); hang(q,-4530,236,0,-1); M.prop("sign_infirmary",(*q.f(-4530,241),146),180)
    q.box(-5200,a1,240,326,32.7,33,"lino_grey",96)
    # infirmary
    q.box(-4696,a1,6,232,32.7,33,"lino_grey",96); s=-4650
    for k in range(2): t=60; s=-4610+k*130; q.box(s-40,s+40,14,172,50,60,"laminate_white",64) if 0 else None; q.box(s-26,s+26,14,132,48,57,"upholstery_sky",64); q.box(s-27,s+27,12,134,43,48,"galvanised",64); [q.box(u-1.5,u+1.5,v-1.5,v+1.5,33,43,"galvanised",64) for u in(s-24,s+24) for v in(16,130)]; q.box(s-18,s+18,16,40,57,62,"laminate_white",64)
    P("sink_bench",-4680,190,sp) if 0 else None; P("cupboard_tall",-4378,70,sp+180); P("cupboard_tall",-4378,120,sp+180); P("desk_small",-4390,190,sp+180); P("chair_library",-4430,190,sp); P("bin_small",-4676,212,0)
    M.remove(*[i for i,e in list(M.ids.items()) if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="light_rect" and abs(e["origin"][0]+1215)<1 and a0<e["origin"][1]<a1])      # wing() put classroom lights down the middle, now the hallway
    for s in(-5100,-4840,-4580): light(M,(*q.f(s,283),150),200)
    for s,t in((-5560,96),(-5560,285),(-5560,474),(-5290,120),(-5290,450),(-4530,110)): light(M,(*q.f(s+30,t),150),950 if s==-5290 else 700 if t==285 else 420)
    # way out at the far end (note 81): door, steps, and a covered walk on to the yard
    E=M.ids; bb=lambda i:(lambda v:(v.min(0),v.max(0)))(M.verts(E[i]))
    for i,e in list(E.items()):
        if e.type!="CMapMesh": continue
        a,b=bb(i)
        if a[0]>-1505 and b[0]<-925 and a[1]>-4359.5 and b[1]<-4340 and b[0]-a[0]>500 and a[2]<110 and b[2]>103: M.remove(i)         # end wall and the strip across it
        elif a[0]>-1786 and b[0]<-1196 and a[1]>-4352 and b[1]<-4250 and not(b[2]>170) and b[2]>-3: M.remove(i)                          # the old porch and ramp
    for t0,t1,z0,z1 in((0,254,30,176),(312,570,30,176),(254,312,143,176)): q.box(-4358,-4350,t0,t1,z0,z1,"cream_panel",160)
    td=next(i for i,e in E.items() if e.type=="CMapEntity" and "overpass_metal_door01" in str(e["entity_properties"].get("model",""))); e=M.clone(E[td]); e["origin"]=(-1213.-29,-4386.,32.); e["angles"]=(0.,0.,0.)
    for x0,x1,z0,z1 in((-1245,-1242,32,146),(-1184,-1181,32,146),(-1245,-1181,143,147)): M.box((x0,-4359.5,z0),(x1,-4348.5,z1),"white_paint",64)
    M.box((-1345,-4350,-4),(-1176,-4286,32),"concrete_agg",128); [M.box((-1345,-4286+k*14,-4),(-1221,-4272+k*14,24-8*k),"concrete_agg",128) for k in range(3)]
    M.box((-1345,-4244,-4),(-1221,-3269,1.8),"concrete_agg",128); red,w="painted_red","white_paint"
    M.box((-1362,-4350,143),(-1168,-4240,149),"corrugated_grey",64); M.box((-1362,-4240,143),(-1204,-3262,149),"corrugated_grey",64)
    for x in(-1362,-1208): M.box((x,-4240,134),(x+5,-3262,151),red,64)
    M.box((-1173,-4350,134),(-1168,-4240,151),red,64)
    for k in range(8): y=-4236+k*138; [M.box((x,y,0),(x+6,y+6,143),red,64) for x in(-1357,-1213)]; M.box((-1357,y,134),(-1207,y+6,143),red,64)
    for z in(52,72): M.box((-1180,-4348,z),(-1176,-4288,z+6),w,64); M.box((-1218,-4290,z),(-1176,-4286,z+6),w,64)
    M.box((-1362,-4350,134),(-1357,-4240,151),red,64)          # the cover that ran west to the car park side is gone with the path it met (note 99); this closes the roof edge
    for i,e in E.items():
        if e.type=="CMapEntity" and "tree_maple" in str(e["entity_properties"].get("model","")) and abs(e["origin"][0]+1280)<6 and abs(e["origin"][1]+3880)<6: e["origin"]=(-1610.,-3560.,0.)
