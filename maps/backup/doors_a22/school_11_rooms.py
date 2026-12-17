"""Interiors, part 1: the long building (dartboard, music and workbench rooms) and the first classroom of the north block; sign letters."""
from rooms import Wing, light, furnish, part, lengthwise, sweep
def build(M):
    E=M.ids; mesh=lambda i:i in E and E[i].type=="CMapMesh"
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def find(lo,hi): return [i for i in list(E) if mesh(i) and (lambda a,b:all(abs(a[k]-lo[k])<3 and abs(b[k]-hi[k])<3 for k in range(3)))(*box_of(i))]
    def clear(pred): M.remove(*[i for i,e in list(E.items()) if e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).startswith("models/shared/wall_bay") and pred(*e["origin"][:2])])
    M.prop("sign_liminellesmere",(-2145,-6836.4,23),270)                         # the user's own name for it
    R=lambda n,w,*P:[w.prop(n,*p) for p in P]
    # ======== the long building ========
    up=find((4004,402,30),(4468,2306,176)); rf=find((3982,392,176),(4490,2316,236)); assert len(up)==1 and len(rf)==1,(up,rf); M.remove(*up,*rf)
    clear(lambda x,y:(abs(x-4004)<2 or abs(x-4468)<2) and 402<y<2306)
    w=Wing(M,lambda s,t:(4004+t,s),464,180); s0,s1=402,2306; p=(s1-s0)/12; Y=lambda k:s0+k*p
    w.roof(s0,s1); w.box(s0,s0+8,0,464,30,176,"cream_panel",160); w.box(s1-8,s1,0,464,30,176,"cream_panel",160)
    w.side(s0,s1,["rib","door","win_a","win_a","win_a","win_b","win_a","win_b","door","win_b","win_a","win_b"]); w.side(s0,s1,["win_a","rib","win_a","win_b","win_a","win_b","win_a","win_b","win_a","win_b","rib","win_b"],True)
    w.partition(Y(4),door=(386,452)); w.partition(Y(8),door=(386,452)); w.frames([Y(k) for k in range(1,12) if k not in(4,8)],(s0+8,s1-8))
    for k in range(12):
        for t in(132,332): w.prop("light_trough",Y(k+.5),t,w.ceil(t)-1,0 if k%2 else 0)
        if k%2==0: light(M,(*w.f(Y(k+1),232),150))
    # dartboard room: brown carpet, lino by the door, blue pinboard end wall (28:59)
    w.box(s0+8,Y(4)-4,90,458,30,32.6,"carpet_brown",96); w.box(s0+8,Y(4)-4,6,90,30,32.6,"lino_terracotta",128); w.box(s0+8,s0+10,10,454,62,172,"felt_blue",96); w.box(s0+10,s0+11,10,454,32,62,"wood_orange",96); w.box(s0+10,s0+11.4,300,304,62,172,"wood_orange",64)
    for t in(150,250): w.prop("dartboard",s0+12,t,122,-90)
    for t,z in((196,104),(330,110),(356,110),(382,104)): w.box(s0+10,s0+10.6,t,t+22,z,z+32,"posters",88)
    R("chair_stack_black",w,(s0+60,330,None,100),(s0+64,372,None,80),(s0+100,410,None,160)); w.prop("table_white",s0+92,250,None,90); w.prop("box_recycle",s0+92,236,w.floor+36.6,0); w.prop("box_recycle",s0+96,262,None,40)
    R("table_white",w,(Y(2)+40,400,None,0),(Y(3)+20,400,None,0),(Y(3)+20,330,None,90),(Y(2)+60,200,None,20)); R("chair_stack_black",w,(Y(3)+90,60,None,200),(Y(3)+100,100,None,170)); R("chair_blue",w,(Y(2)+52,356,None,180),(Y(3)+10,290,None,40),(Y(2)+20,206,None,-60))
    for k in(1,2,3): w.prop("curtain_rose",Y(k),455,82,180)
    # music room: keyboards along the window wall, an upright piano, chairs (29:56 to 30:24)
    w.box(Y(4)+4,Y(8)-4,6,458,30,32.6,"carpet_brown",96)
    for k in range(6):
        s=Y(4)+74+k*92; w.prop("table_blue",s,46,None,0); w.prop("keyboard_piano",s,42,w.floor+35.9,180); w.prop("chair_blue" if k%3==2 else "chair_blue",s+6,98,None,(8,-12,20)[k%3])
    w.prop("piano_upright",Y(8)-36,180,None,90); w.prop("piano_upright",Y(4)+30,200,None,-90); R("table_white",w,(Y(6),404,None,0),(Y(6)+86,404,None,0)); w.prop("keyboard_piano",Y(6)+4,402,w.floor+37.2,0); R("chair_stack_blue",w,(Y(5),410,None,180),(Y(5)+38,416,None,170)); R("chair_blue",w,(Y(6)-40,300,None,60),(Y(7)-20,250,None,-100),(Y(5)+70,240,None,10))
    for a,t,z in((Y(4)+4,250,96),(Y(4)+4,310,96),(Y(8)-4.8,270,96),(Y(8)-4.8,330,96)): w.box(a,a+.8,t,t+48,z,z+36,"posters",96)
    for k in(5,6,7): w.prop("curtain_rose",Y(k),455,82,180); w.prop("curtain_rose",Y(k),9,82,0)
    # workbench room: big benches with stools (31:00, 31:04)
    w.box(Y(8)+4,s1-8,6,458,30,32.6,"carpet_charcoal",96)
    for i,s in enumerate((Y(9)+10,Y(10)+10,Y(11)+10)):
        for j,t in enumerate((150,330)):
            w.prop("table_work",s,t,None,0)
            for a,b,r in((-64,-18,90),(-64,18,90),(64,-18,270),(64,18,270),(-20,50,180),(20,50,180)): w.prop("stool_lab",s+a*.82+(i*7+j*5)%5,t+b*1.15,None,r+i*17)
    w.box(s1-10,s1-8,80,384,70,134,"felt_black",96); [w.box(s1-11,s1-8,a,b,c,d,"wood_orange",96) for a,b,c,d in((76,388,66,70),(76,388,134,138),(76,80,66,138),(384,388,66,138))]; w.box(s1-10.6,s1-10,110,206,84,122,"posters",96)
    for k in(9,10,11): w.prop("curtain_grey",Y(k),455,82,180); w.prop("curtain_grey",Y(k),9,82,0)
    # ======== north block: first classroom and the lobby behind the main porch ========
    x0,x5,x1=2042,2839,3636; M.remove(9127,9128)
    clear(lambda x,y:(abs(y-1440)<2 or abs(y-1984)<2) and x0<x<x1)
    n=Wing(M,lambda s,t:(s,1440+t),544,270); p=(x1-x0)/10; X=lambda k:x0+k*p; x5=X(5)
    n.roof(x0,x1); n.box(x1-8,x1,0,544,30,176,"cream_panel",160); n.box(x0,x0+8,0,544,30,176,"cream_panel",160)
    n.side(x0,x1,["half_l","win_b","win_a","win_b","door","half_l","win_a","win_b","=wall_bay_door","rib"]); n.side(x0,x1,["win_b","win_a","rib","win_a","win_b","half_r","win_a","win_b","=wall_bay_glassdoor_r","=wall_bay_door"],True)
    sm=X(4.5); part(n,sm,146,538); part(n,sm-157,6,146,[80],swing=-1); part(n,sm+157,6,146,[80],swing=1); lengthwise(n,146,sm-157,sm+157); n.partition(X(8),door=None);      # small foyer, no hallway (note 28); the end section was bathrooms (29)
    n.frames([X(6),X(7),X(9)],(X(6)-4,X(6)+4)); furnish(n,sm+4,X(8)-4,"rows",51,1,(sm+157,))
    n.box(sm+4,X(8)-4,6,538,30,32.7,"carpet_charcoal",96); n.box(X(8)+4,x1-8,6,538,30,32.7,"lino_terracotta",128)
    n.frames([X(k) for k in(1,2,3)],(x0+8,x1-8))
    n.box(x0+8,sm-4,6,538,30,32.7,"carpet_charcoal",96); n.box(sm-153,sm+153,6,142,32.7,33,"lino_terracotta",128); light(M,(*n.f(sm+60,76),150),300); later=lambda:sweep(M,sm-228,sm+228,1440,1600)
    for k in range(10):
        for t in(150,394): n.prop("light_trough",X(k+.5),t,n.ceil(t)-1,90 if 0 else 0)
        if k%2==0 and k<8: light(M,(*n.f(X(k)+p*(1.15 if k==4 else 1),272),150))
    # blackboard wall with its orange frames, recycling box, stacks of blue chairs, hexagon table (34:40, 34:49)
    import copy; nb=copy.copy(n); nb.f=lambda s_,t_:n.f(s_,t_+40); s=sm-4; nb.box(s-1.6,s,120,330,66,134,"felt_black",96); nb.box(s-1.6,s,120,330,138,170,"felt_black",96)
    for a,b,c,d in((114,336,62,66),(114,336,134,138),(114,120,62,172),(330,336,62,172)): nb.box(s-3,s,a,b,c,d,"wood_orange",96)
    nb.box(s-2.4,s-1.6,136,170,139,169,"posters",70); nb.box(s-2.4,s-1.6,286,316,84,116,"posters",60); n.box(x0+8,x0+10,150,390,70,136,"felt_black",96); n.box(x0+10,x0+10.8,180,280,84,124,"posters",96)
    n.prop("desk_small",s-34,420,None,0); n.prop("box_recycle",s-34,420,n.floor+35.6,30); R("chair_stack_blue",n,(s-60,190,None,70),(s-64,236,None,100),(s-100,210,None,60),(s-104,262,None,85)); R("chair_blue",n,(s-130,150,None,40),(X(2)+30,214,None,120),(X(1)+20,352,None,0),(X(1)+86,330,None,180))
    n.prop("table_hex",X(2)+70,280,None,20); n.prop("table_hex",X(1)-40,400,None,50)
    for a,t in((X(1)-10,150),(X(1)+22,150),(X(1)-10,213),(X(1)+22,213)): n.prop("table_blue",a,t,None,0)
    R("table_white",n,(X(3)+40,470,None,90),(X(2)+90,478,None,90),(X(1)+40,480,None,90)); R("chair_blue",n,(X(1)-60,160,None,-90),(X(1)+70,206,None,90),(X(3)+46,430,None,180)); later()
    for k in(1,2,3): n.prop("curtain_grey",X(k),535,82,180); n.prop("curtain_grey",X(k),9,82,0)
