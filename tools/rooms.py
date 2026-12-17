"""Hollow classroom wings: walls with real window holes, clear glass, vaulted ceilings with timber beams.
   A Wing is described along its length (s) and across its width (t, 0 at the front wall)."""
class Wing:
    def __init__(q,M,f,W,yaw0,ridge=236,eave=176,floor=32.6,over=22,bays="open_bay"):
        q.bays=bays
        q.M,q.f,q.W,q.yaw0,q.ridge,q.eave,q.floor,q.over=M,f,W,yaw0,ridge,eave,floor,over; q.sign=1 if yaw0 in(270,0) else -1; o_,s_,t_=f(0,0),f(1,0),f(0,1); import math; q.spin=1 if (s_[0]-o_[0])*(t_[1]-o_[1])-(s_[1]-o_[1])*(t_[0]-o_[0])>0 else -1; q.spin0=math.degrees(math.atan2(s_[1]-o_[1],s_[0]-o_[0]))-yaw0
    def box(q,s0,s1,t0,t1,z0,z1,m,rep=128):
        a,b=q.f(s0,t0),q.f(s1,t1); return q.M.box((min(a[0],b[0]),min(a[1],b[1]),z0),(max(a[0],b[0]),max(a[1],b[1]),z1),m,rep)
    def sheet(q,pts,s0,s1,mats,rep=128):
        """extrude a (t,z) outline from s0 to s1; mats: one per edge, then both ends"""
        n=len(pts); v=[(*q.f(s,t),z) for s in(s0,s1) for t,z in pts]; f=[list(range(n)),list(range(2*n-1,n-1,-1))]+[[(i+1)%n,i,n+i,n+(i+1)%n] for i in range(n)]; m=[mats[-1],mats[-1]]+list(mats[:n])
        try: return q.M.poly(v,f,m,rep)
        except AssertionError: return q.M.poly(v,[x[::-1] for x in f],m,rep)
    def prop(q,n,s,t,z=None,turn=0): return q.M.prop(n,(*q.f(s,t),q.floor if z is None else z),(q.yaw0+turn)%360)       # turn 0 faces out through the front wall
    def beam(q,a,b,w,h,m): q.M.beam((*q.f(a[0],a[1]),a[2]),(*q.f(b[0],b[1]),b[2]),w,h,m,64)
    def ceil(q,t): m=q.W/2; return q.eave+(q.ridge-8-q.eave)*(1-abs(t-m)/m)
    def roof(q,s0,s1,fascia="painted_red",gables=(True,True)):
        W,m,o=q.W,q.W/2,q.over; c="ceiling_white"; q.M.__dict__.setdefault("rooms",[]).append((q,s0,s1))
        for T in(lambda t:t,lambda t:W-t): q.sheet([(T(-o),q.eave),(T(6),q.eave),(T(m),q.ridge-8),(T(m),q.ridge),(T(-o),q.eave+8)],s0-(10 if gables[0] else 0),s1+(10 if gables[1] else 0),["cream_panel",c,c,"cream_ribbed",fascia,"cream_panel"],64)
        for k,s in enumerate((s0,s1-8)):
            if gables[k]: q.gable(s,s+8,"cream_panel")
    def gable(q,a,b,m): q.sheet([(6,q.eave-.5),(q.W-6,q.eave-.5),(q.W/2,q.ridge-7)],a,b,[m,m,m,m],160)
    def side(q,s0,s1,kinds,far=False,inner="wood_orange"):
        """one long wall. kinds: per section win_a win_b rib half_l half_r door"""
        W,n=q.W,len(kinds); p=(s1-s0)/n; T=(lambda a,b:(W-b,W-a)) if far else (lambda a,b:(a,b)); yaw=(q.yaw0+180)%360 if far else q.yaw0; sg=-q.sign if far else q.sign; t0,t1=T(0,6)
        def wb(a,b,z0,z1): return q.box(a,b,t0,t1,z0,z1,"cream_panel",160)
        runs=[]; a=s0
        for k,kd in enumerate(kinds):
            if kd in("door","foyer"): c=s0+(k+(1 if kd=="foyer" else .5))*p; runs.append((a,c-59)); a=c+59
        runs.append((a,s1)); nrm=q.f(0,1); o=q.f(0,0); d=tuple((x-y)*(-1 if far else 1) for x,y in zip(nrm,o))+(0,)
        for a,b in runs: e=wb(a,b,30,84); q.M.paint(e["nodeID"],inner,96,normal=d)
        e=wb(s0,s1,132,139); q.M.paint(e["nodeID"],inner,96,normal=d); e=wb(s0,s1,163,q.eave); q.M.paint(e["nodeID"],inner,96,normal=d)
        for k in range(n+1):
            c=s0+k*p; a,b=max(s0,c-7),min(s1,c+7)
            for z0,z1 in((84,132),(139,163)):
                if z0==84 and 0<k<n+1 and kinds[k-1]=="foyer": continue
                e=wb(a,b,z0,z1); q.M.paint(e["nodeID"],inner,96,normal=d)
        names={k:q.bays+v for k,v in(("win_a","_a"),("win_b","_b"),("rib","_ribbed"),("half_l","_half_l"),("half_r","_half_r"),("door","_door"))}; gt=T(2.4,3.6)
        for k,kd in enumerate(kinds):
            a,b=s0+k*p+7,s0+(k+1)*p-7; c=(a+b)/2; solid=None; hole=(a,b)
            if kd=="-": continue
            if kd=="foyer":                                                    # two sections: glazed double doors in the middle
                c=s0+(k+1)*p
                for x,y in((c-p+7,c-59),(c+59,c+p-7)): e=wb(x,y,84,132); q.M.paint(e["nodeID"],inner,96,normal=d); q.box(x,y,*gt,139,163,"glass_clear",64)
                q.M.prop("open_bay_foyer",(*q.f(c,W if far else 0),0),yaw); q.M.prop("room_doors",(*q.f(c,t0+3 if not far else t1-3),32),yaw); continue
            if kd[0]=="=":                                                     # keep an ordinary closed section outside, plain wall inside
                for z0,z1 in((84,132),(139,163)): e=wb(a,b,z0,z1); q.M.paint(e["nodeID"],inner,96,normal=d)
                q.M.prop(kd[1:],(*q.f(c,W if far else 0),0),yaw); continue
            if kd=="rib": solid,hole=(a,b),None
            elif kd in("half_l","half_r"):
                lo,hi=((a,c-1.5*sg) if (kd=="half_l")==(sg>0) else (c+1.5*sg*(1 if kd=="half_r" else -1)*(-1),b)); lo,hi=min(lo,hi),max(lo,hi); solid=(lo,hi); hole=(hi,b) if lo<=a+1 else (a,lo)
            elif kd=="door":
                hole=None
                for x,y in((a,c-59),(c+59,b)): e=wb(x,y,84,132); q.M.paint(e["nodeID"],inner,96,normal=d)
                q.M.prop("room_doors",(*q.f(c,t0+3 if not far else t1-3),32),yaw)
            if solid: e=wb(*solid,84,132); q.M.paint(e["nodeID"],inner,96,normal=d)
            if hole: q.box(*hole,*gt,84,132,"glass_clear",64)
            q.box(a,b,*gt,139,163,"glass_clear",64); q.M.prop(names[kd],(*q.f(c,W if far else 0),0),yaw)
    def partition(q,s,m1="ceiling_white",m2=None,door=None,wood=True):
        """wall across the wing from floor to ceiling; door = (t0,t1) opening"""
        a,b=s-4,s+4; spans=[(6,q.W-6)] if not door else [(6,door[0]),(door[1],q.W-6)]
        for x,y in spans: q.box(a,b,x,y,30,q.eave,m1,128)
        if door: q.box(a,b,*door,132,q.eave,m1,128); [q.box(a-1.5,b+1.5,x-2,x+2,30,134,"wood_orange",96) for x in door]; q.box(a-1.5,b+1.5,door[0]-2,door[1]+2,130,134,"wood_orange",96)
        q.gable(a,b,m1)
        if wood:
            for e,g in((a-1.2,a),(b,b+1.2)):
                for x,y in spans: q.box(e,g,x,y,32,66,"wood_orange",96)
    def frames(q,ss,ext=None):
        for s in ss:
            for T in(lambda t:t,lambda t:q.W-t): a,b=(s,T(8),q.ceil(8)-5),(s,T(q.W/2),q.ceil(q.W/2)-5); q.beam(a,b,5,11,"wood_beam")
        a,b=ext or (min(ss)-4,max(ss)+4); q.beam((a,q.W/2,q.ridge-16),(b,q.W/2,q.ridge-16),5,9,"wood_beam")
def light(M,pos,lm=1200):
    """copy one of the user's own room lights to a new place"""
    t=M.tlight if hasattr(M,"tlight") else next(e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="light_rect"); M.tlight=t; e=M.clone(t); e["origin"]=tuple(map(float,pos)); M.count("added lights"); q=e["entity_properties"]; q["brightness_lumens"]=str(int(lm)); q["range"]="640"   # the source is a 250 lm verandah light reaching 256 units: black in a 464 wide wood room (seen in CS2)
    return e
    # ---- walls that do not cross the whole wing, under a vaulted ceiling ----
def _cols(q,t0,t1): m=q.W/2; return [(t0,m),(m,t1)] if t0<m<t1 else [(t0,t1)]
def part(q,s,t0,t1,doors=(),m="ceiling_white",swing=0):
    """cross wall at s from t0 to t1 with single door openings centred at `doors`; swing=+-1 hangs an open door on that side, 2 a closed one"""
    x=t0; top=lambda t:q.ceil(t)-1
    for c in sorted(doors):
        for a,b in _cols(q,x,c-29): q.sheet([(a,30),(b,30),(b,top(b)),(a,top(a))],s-4,s+4,[m]*5,128)
        for a,b in _cols(q,c-29,c+29): q.sheet([(a,134),(b,134),(b,top(b)),(a,top(a))],s-4,s+4,[m]*5,128)
        trim(q,s,c,1); hang(q,s,c,1,swing); x=c+29
    for a,b in _cols(q,x,t1): q.sheet([(a,30),(b,30),(b,top(b)),(a,top(a))],s-4,s+4,[m]*5,128)
def lengthwise(q,t,s0,s1,doors=(),m="ceiling_white",swing=0):
    """wall along the wing at t from s0 to s1"""
    x=s0; top=lambda t:q.ceil(t)-1; P=lambda a,b,z:q.sheet([(t-4,z),(t+4,z),(t+4,top(t+4)),(t-4,top(t-4))],a,b,[m]*5,128)
    for c in sorted(doors): P(x,c-29,30); P(c-29,c+29,134); trim(q,c,t,0); hang(q,c,t,0,swing); x=c+29
    P(x,s1,30)
def trim(q,s,t,across):
    for k in(-1,1): q.box(*((s-5.5,s+5.5,t+k*29-2,t+k*29+2) if across else (s+k*29-2,s+k*29+2,t-5.5,t+5.5)),30,134,"wood_orange",96)
    q.box(*((s-5.5,s+5.5,t-31,t+31) if across else (s-31,s+31,t-5.5,t+5.5)),130,134,"wood_orange",96)
def door_rec(M,e,hinge,closed,opn,kind):
    """note a door for school_17_glass_doors: the prop e is replaced by a swinging leaf hinged at `hinge` (world, on the middle of the wall),
       lying along `closed` (world direction, along the wall) when shut and opening towards `opn` (world direction, into the room)"""
    if abs(e["origin"][2]-(hinge[2]-30))<.01: hinge=(hinge[0],hinge[1],hinge[2]-30)        # rooms on the ground (Low) stand 30 lower, and so do their doors
    M.__dict__.setdefault("doorlist",[]).append(dict(eid=e["nodeID"],hinge=tuple(map(float,hinge)),closed=tuple(map(float,closed[:2])),open=tuple(map(float,opn[:2])),kind=kind))
def wdir(q,ds,dt):
    """world direction of a step along s and t"""
    a,b=q.f(0,0),q.f(ds,dt); return (b[0]-a[0],b[1]-a[1])
def hang(q,s,t,across,swing):
    if not swing: return
    if swing==2: e=q.prop("door_single",s,t,32.6,q.spin0 if across else 0)
    else: e=q.prop("door_single",s+swing*33,t+31,32.6,0) if across else q.prop("door_single",s-31,t+swing*33,32.6,q.spin0)      # 31: the open leaf stands clear of the opening (TF2 players are 49 wide)
    e["scales"]=(1.,1.,.86); sw=1 if swing==2 else swing
    if across: door_rec(q.M,e,(*q.f(s,t+28),32.6),wdir(q,0,-1),wdir(q,sw,0),"low")
    else: door_rec(q.M,e,(*q.f(s-28,t),32.6),wdir(q,1,0),wdir(q,0,sw),"low")
FURN=("table_","chair_","desk_","bookcase_","bin_","computer_","stool_","cupboard_","bench_s","bench_w","bench_m","sink_","couch_","armchair_","kitchen","fridge","machine_","fume_","cabinet_f","keyboard","piano","box_")
def sweep(M,x0,x1,y0,y1):
    """take furniture I placed out of a rectangle, e.g. where a door swings"""
    L=[i for i,e in M.ids.items() if e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).startswith("models/shared/") and e["entity_properties"]["model"].split("/")[-1].startswith(FURN) and x0<e["origin"][0]<x1 and y0<e["origin"][1]<y1]
    M.remove(*L); M.count("furniture cleared",len(L))
# ---------------- furnishing ----------------
import random
def board(q,s,t0,t1,face,kind="black"):
    """board on a cross wall at s; face=+1 looks along +s. black, white, pin (posters on felt)"""
    a,b=(s,s+1.6*face); lo,hi=min(a,b),max(a,b); q.box(lo,hi,t0,t1,70,134,{"black":"felt_black","white":"laminate_white","pin":"felt_blue","brown":"carpet_brown"}[kind],96); c,d=(s,s+3*face); lo,hi=min(c,d),max(c,d)
    for x,y,u,v in((t0-5,t1+5,66,70),(t0-5,t1+5,134,138),(t0-5,t0,66,138),(t1,t1+5,66,138)): q.box(lo,hi,x,y,u,v,"wood_orange" if kind!="white" else "galvanised",96)
def posters(q,s,face,P):
    for t,z,w_,h in P: a,b=s,s+.8*face; q.box(min(a,b),max(a,b),t,t+w_,z,z+h,"posters",96)
def furnish(q,a,b,style,seed,near=1,doors=()):
    """fill the room between a and b. near: which end (+1 = b end, -1 = a end) has the board. doors: s positions to keep clear at the front wall"""
    R=random.Random(seed); W=q.W; L=b-a; e=b if near>0 else a; f=-near; turn=lambda g:q.spin0+(0 if g>0 else 180)                # prop turn that makes it look along +s (g=1) or -s
    S=lambda x:e+f*x; P=q.prop; jig=lambda k:R.uniform(-k,k); free=lambda s,t:all(abs(s-d)>78 or t>170 for d in doors)
    if style in("rows","computers"):
        board(q,e,W*.28,W*.72,f,"white" if style=="computers" else R.choice(("black","black","white"))); P("desk_teacher",S(74),W*.3,None,turn(f)+jig(6)); P("chair_blue",S(44),W*.3,None,turn(f)+jig(20)); P("clock_wall",S(1),W*.8,150,turn(f)); n=max(1,int((L-250)/96))
        for i in range(n):
            for t in(W*.2,W*.43,W*.66,W*.87):
                s=S(170+i*96)
                if not free(s,t) or R.random()<.12: continue
                P("table_blue" if style=="computers" else R.choice(("table_white","table_blue")) if i==0 and R.random()<.3 else "table_white",s+jig(3),t+jig(4),None,90+jig(3)); ch=1 if R.random()<.4 else 2
                for c in range(ch): P("chair_blue",s+f*26+jig(4),t+(c*2-1)*15*(ch>1)+jig(4),None,turn(-f)+jig(16))
                if style=="computers": P("computer_flat",s-f*3,t-16,q.floor+36.6,turn(f)); P("computer_flat",s-f*3,t+16,q.floor+36.6,turn(f))
    elif style=="groups":
        board(q,e,W*.22,W*.64,f,"black"); board(q,e,W*.7,W*.94,f,"pin"); posters(q,e+f*1.8,f,((W*.73,78,48,36),(W*.84,90,30,40))); P("desk_teacher",S(70),W*.8,None,turn(f)+jig(10)); n=max(1,int((L-170)/170))
        for i in range(n):
            for t in(W*.27,W*.72):
                s=S(210+i*170)+jig(10)
                if not free(s,t): continue
                P("table_hex",s,t,None,jig(40))
                for k in range(6):
                    if R.random()<.72: g=k*60+30+jig(8); import math; P("chair_blue",s+math.cos(math.radians(g))*52,t+math.sin(math.radians(g))*52,None,(g+180)*q.spin+q.spin0+jig(10))
    elif style=="art":
        board(q,e,W*.3,W*.6,f,"white"); P("sink_bench",S(24),W*.8,None,turn(f)); n=max(1,int((L-150)/150))
        for i in range(n):
            for t in(W*.3,W*.7):
                s=S(150+i*150)
                if not free(s,t): continue
                P("table_work",s,t,None,0)
                for x,y in((-54,-20),(-54,20),(54,-20),(54,20)):
                    if R.random()<.75: P("stool_lab",s+x+jig(5),t+y+jig(5),None,R.uniform(0,360))
        P("cupboard_tall",S(20),W*.12,None,turn(f)); P("cupboard_tall",S(20),W*.12+50,None,turn(f))
    elif style=="store":
        for k in range(4): P("cupboard_tall",S(18),60+k*50,None,turn(f)) if 60+k*50<W-40 else None
        for k in range(5): P(R.choice(("chair_stack_blue","chair_stack_blue","chair_stack_black")),S(L*.3+k*44)+jig(8),W-44+jig(6),None,R.uniform(0,360))
        for k in range(3): P("table_white",S(L*.62),W*.4+k*36,None,0); P("box_recycle",S(L*.62)+jig(8),W*.4+k*36,q.floor+37.2,R.uniform(0,360))
    elif style=="empty":                                                          # cleared out: one chair facing the board, a few things left behind
        board(q,e,W*.28,W*.72,f,"black"); P("chair_blue",S(L*.55),W*.5,None,turn(-f)); P("box_recycle",S(40),W*.86,None,30); P("chair_stack_blue",S(L-46),W*.86,None,turn(f)+30); P("clock_wall",S(1),W*.8,150,turn(f))
    if style in("rows","groups","empty"):
        o=a if near>0 else b; P("bookcase_low",o-f*12*1,W*.36,None,turn(-f)); P("bookcase_low",o-f*12,W*.5,None,turn(-f)) if style!="empty" else None; posters(q,o,-f,((W*.3,96,48,36),(W*.48,100,48,36),(W*.62,92,36,44)))
    P("bin_small",S(22),W*.2,None,0)
