"""Interiors, part 2: every stand-alone classroom block. The video never goes inside these, so layouts are guesses in the same style."""
from rooms import Wing, light, furnish
def build(M):
    E=M.ids; mesh=lambda i:i in E and E[i].type=="CMapMesh"; cb,cc,lt="carpet_brown","carpet_charcoal","lino_terracotta"
    def box_of(i): v=M.verts(E[i]); return v.min(0),v.max(0)
    def inside(x0,x1,y0,y1,z0,z1): return [i for i in list(E) if mesh(i) and (lambda a,b:a[0]>x0 and b[0]<x1 and a[1]>y0 and b[1]<y1 and a[2]>z0 and b[2]<z1)(*box_of(i))]
    def big(L,n=20000): return [i for i in L if (lambda a,b:(b-a)[0]*(b-a)[1]>n and (b-a)[2]>30)(*box_of(i))]
    def clear(pred): M.remove(*[i for i,e in list(E.items()) if e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).startswith("models/shared/wall_bay") and pred(*e["origin"][:2])])
    def wing(f,W,yaw,s0,s1,front,back,rooms,fascia="cream_panel",shell=True,**k):
        """rooms: (first section, last section+1, floor, style, board end, doorway to next room or None)"""
        q=Wing(M,f,W,yaw,**k); n=len(front); p=(s1-s0)/n; X=lambda j:s0+j*p; q.roof(s0,s1,fascia); [q.box(a,b,0,W,30,176,"cream_panel",160) for a,b in((s0,s0+8),(s1-8,s1))]; q.side(s0,s1,front); q.side(s0,s1,back,True); cuts=[r[0] for r in rooms[1:]]
        for r,c in zip(rooms,cuts): q.partition(X(c),door=r[5])
        q.frames([X(j) for j in range(1,n) if j not in cuts],(s0+8,s1-8))
        for i,(a,b,fl,st,nr,_) in enumerate(rooms):
            A=X(a)+(4 if a else 8); B=X(b)-(4 if b<n else 8); q.box(A,B,6,W-6,30,32.7,fl,96); furnish(q,A,B,st,int(abs(s0))%97+i*7+3,nr,[X(j+.5) for j in range(a,b) if front[j]=="door"])
        for j in range(n):
            for t in(W*.28,W*.72): q.prop("light_trough",X(j+.5),t,q.ceil(t)-1,0)
            if j%2==0: light(M,(*q.f(min(X(j+1),s1-60),W/2),150))
        return q
    # ======== south block on the asphalt court ========
    M.remove(7506,7507); clear(lambda x,y:(abs(y-676)<2 or abs(y-132)<2) and 2042<x<3636)
    wing(lambda s,t:(s,676-t),544,90,2042,3636,["half_l","win_a","=wall_bay_glassdoor_r","win_b","win_a","half_r","win_b","=wall_bay_glassdoor_l","door","rib"],["win_a","rib","win_b","win_a","win_b","win_a","rib","win_b","win_a","win_b"],
        ((0,4,cc,"groups",-1,(440,506)),(4,7,cb,"rows",1,(440,506)),(7,10,lt,"art",1,None)),"painted_red")
    # ======== the two blocks by the hall and courts ========
    for lo,up,rf,x0,x1,F,front,rooms in((9151,9152,9153,-2143,-549,2261,["win_a","win_b","win_a","win_b","win_a","door","win_a","win_b","rib","win_b"],((0,5,cb,"rows",-1,(40,106)),(5,10,cc,"groups",1,None))),
                                         (9179,9180,9181,271,1865,2255,["rib","win_b","win_a","door","win_a","win_b","win_a","win_b","win_a","win_b"],((0,5,cc,"computers",-1,(440,506)),(5,10,cb,"empty",1,None)))):
        M.remove(up,rf); clear(lambda x,y:(abs(y-F)<2 or abs(y-F-544)<2) and x0<x<x1)
        wing(lambda s,t,F=F:(s,F+t),544,270,x0,x1,front,["win_b","win_a","rib","win_a","win_b","win_a","win_b","rib","win_b","win_a"],rooms)
    # ======== classroom beside the car park, entered from the covered link ========
    x0,x1,y0,y1=-1500,-930,-5700,-4350; M.remove(*big(inside(x0-30,x1+30,y0-20,y1+20,28,260))); clear(lambda x,y:(abs(x-x0)<2 or abs(x-x1)<2) and y0<y<y1)
    wing(lambda s,t:(-930-t,s),570,0,y0,y1,["win_a","win_b","door","win_b","win_a","rib","win_b","win_a"],["win_a","win_b","win_a","win_b","win_a","win_b","win_a","win_b"],((0,4,cb,"groups",-1,(470,536)),(4,8,cc,"rows",1,None)),"painted_red",ridge=252,over=16,bays="open_bay166")
    # ======== the long classroom facing the driveway, entered from the covered link behind it ========
    x0,x1,y0,y1=3234,4474,-4839,-4305; M.remove(*big(inside(x0-20,x1+20,y0-30,y1+30,28,240))); clear(lambda x,y:(abs(y-y0)<2 or abs(y-y1)<2) and x0<x<x1)
    wing(lambda s,t:(s,y0+t),534,270,x0,x1,["half_r","half_r","half_r","half_r","rib","half_l","win_a","win_b"],["door","rib","win_b","win_a","win_b","win_a","rib","win_a"],((0,4,cc,"rows",1,(40,106)),(4,8,lt,"art",1,None)))
    for k in range(3): M.box((3251,y1+14,0 if k else -2),(3371,y1+52-13*k,11*(k+1)-1),"concrete_agg",128)
