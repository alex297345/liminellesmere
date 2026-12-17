"""Rooms the user marked on the notes page (reference/user_notes_2026-12-14.md): the solid wings of the three courtyard buildings, the two western blocks, backstage,
   and roofs for the open-topped compound beside the hall. The user's roofs and doors stay; room furnishing is typical for the subject, not from photos."""
import math, random
from rooms import Wing, light, board, posters, furnish, trim, hang, sweep, door_rec, wdir
FACE={"x+":0,"x-":180,"y+":90,"y-":270}
class Flat(Wing):
    """a solid wing under one of the user's roofs, hollowed out: flat ceiling at 168. s runs along the wing, t inwards from the `front` face"""
    def __init__(q,M,i,front,z0=None):
        v=M.verts(M.ids[i]); lo,hi=v.min(0),v.max(0); q.a,q.b,q.c,q.d=(round(float(x)) for x in(lo[0],hi[0],lo[1],hi[1])); a,b,c,d=q.a,q.b,q.c,q.d; q.id=i; q.z0=float(lo[2]); q.front=front
        f,W={"x+":(lambda s,t:(b-t,s),b-a),"x-":(lambda s,t:(a+t,s),b-a),"y+":(lambda s,t:(s,d-t),d-c),"y-":(lambda s,t:(s,c+t),d-c)}[front]; q.s0,q.s1=(c,d) if front[0]=="x" else (a,b)
        Wing.__init__(q,M,f,W,FACE[front],184,176,bays="open_bay")
    def ceil(q,t): return 168
    def shell(q,doors=(),solid=None,teal=None,plain=()):
        """doors: (face, centre along the face, kind) with kind "teal" (an existing door of the user's, swung open), "new" (same door added) or "bay" (glazed double doors in place of a window section).
           or "single" (one dark door in place of the nearest window section). solid: (s0,s1) part that stays closed off.
           plain: faces whose window sections become plain wall (no windows; the user's courtyard walls). teal: centres for the user's own doors on this block (they are moved there, any left over are taken out); None leaves them where they were"""
        M=q.M; a,b,c,d=q.a,q.b,q.c,q.d; P={k:[] for k in FACE}; teal0=[]
        for i,e in list(M.ids.items()):
            if e.type!="CMapEntity": continue
            m=str(e["entity_properties"].get("model","")).split("/")[-1][:-5]; o=e["origin"]; y=round(e["angles"][1])%360
            if m=="overpass_metal_door01" and a-6<=o[0]<=b+6 and c-6<=o[1]<=d+6: teal0.append(i)
            if not m.startswith("wall_bay_"): continue
            for k,yw in FACE.items():
                at,u=(o[0],o[1]) if k[0]=="x" else (o[1],o[0]); face={"x+":b,"x-":a,"y+":d,"y-":c}[k]; lo,hi=(c,d) if k[0]=="x" else (a,b)
                if y==yw and abs(at-face)<5 and lo<u<hi: P[k].append((u,m[9:],i))
        if teal is not None:
            k=q.front; face={"x+":b,"x-":a,"y+":d,"y-":c}[k]
            for i,u in zip(list(teal0),teal): M.ids[i]["origin"]=(float(face),float(u),32.) if k[0]=="x" else (float(u),float(face),32.)
            M.remove(*teal0[len(teal):]); teal0[:]=teal0[:len(teal)]
        extra=[]
        for n_,(k,u,t_) in enumerate(doors):
            if t_=="single": g=min((p for p in P[k]),key=lambda p:abs(p[0]-u)); assert abs(g[0]-u)<90,(k,u,g); extra.append((k,g[0],g[2]))
        M.remove(q.id); z=min(q.z0,0)
        if q.z0<30: M.box((a,b,0)[:1]+(c,z),(b,d,30),"cream_panel",160)
        if solid: s0,s1=solid; q.box(s0,s1,0,q.W,30,176,"cream_panel",160)
        for k,yw in FACE.items():
            lo,hi=(c,d) if k[0]=="x" else (a,b); sg={0:1,180:-1,90:-1,270:1}[yw]; H=[]; glass=[]; face={"x+":b,"x-":a,"y+":d,"y-":c}[k]; inn=-1 if k[1]=="+" else 1; cut=[(lo,hi)]
            if solid and k[0]==q.front[0]: cut=[(lo,solid[0]),(solid[1],hi)]; cut=[x for x in cut if x[1]-x[0]>2]
            elif solid and abs((lo if 0 else {"x-":a,"x+":b,"y-":c,"y+":d}[k])-(solid[0]))<2: continue
            elif solid and abs({"x-":a,"x+":b,"y-":c,"y+":d}[k]-solid[1])<2: continue
            ok=lambda u:any(x<=u<=y for x,y in cut)
            for u,m,i in P[k]:
                if not ok(u): continue
                w=166 if m.startswith(("166","window")) else 151; h=w/2-3.2; kind=m.split("_",1)[1] if "_" in m else m; pre="open_bay166" if w==166 else "open_bay"
                if any(f==k and t=="bay" and abs(x-u)<40 for f,x,t in doors):
                    M.remove(i); pt=(face,u,0) if k[0]=="x" else (u,face,0); M.prop(pre+"_door",pt,yw); p2=(face+3*inn,u,32) if k[0]=="x" else (u,face+3*inn,32); M.prop("room_doors",p2,yw); H.append((u-59,u+59,30,132)); H.append((u-h,u+h,139,163)); glass.append((u-h,u+h,139,163)); continue
                if any(i==x[2] for x in extra): M.ids[i]["entity_properties"]["model"]=f"models/shared/{pre}_single.vmdl"; continue
                if k in plain: M.ids[i]["entity_properties"]["model"]=f"models/shared/{pre}_plain.vmdl"; M.count("window sections made plain"); continue
                new={"a":"_a","b":"_b","ribbed":"_ribbed","half_l":"_half_l","half_r":"_half_r"}.get(kind)
                if not new or (w==166 and "half" in new): continue
                M.ids[i]["entity_properties"]["model"]=f"models/shared/{pre}{new}.vmdl"; top=(u-h,u+h,139,163); H.append(top); glass.append(top)
                if kind in("a","b"): x=(u-h,u+h,84,132); H.append(x); glass.append(x)
                elif "half" in kind: s=-1 if kind=="half_r" else 1; e=sorted((u+sg*s*-1.5,u+sg*s*72)); x=(*e,84,132); H.append(x); glass.append(x)
            D=[(x,t) for f,x,t in doors if f==k and t=="new"]+[(x,"new") for f,x,_ in extra if f==k]+[((M.ids[i]["origin"][1] if k[0]=="x" else M.ids[i]["origin"][0]),i) for i in teal0 if abs((M.ids[i]["origin"][0] if k[0]=="x" else M.ids[i]["origin"][1])-face)<6 and round(M.ids[i]["angles"][1])%360==yw]
            for u,t in D:                                                          # standing open: at right angles two neighbouring leaves left less room than a TF2 player needs
                e=M.ids[t] if t!="new" else M.clone(M.tdoor); H.append((u-29,u+29,30,143)); sd=1 if round(u) in(366,44,-4180,-4500,3056,2096,-2751) else -1; x,y=face+inn*7.9,u+sd*59; e["origin"]=tuple(map(float,(x,y,32) if k[0]=="x" else (y,x,32))); h_=(face+inn*3,u-28); door_rec(M,e,(*(h_ if k[0]=="x" else h_[::-1]),32),(0,1) if k[0]=="x" else (1,0),(inn,0) if k[0]=="x" else (0,inn),"teal"); e["angles"]=(0.,float((0 if inn>0 else 180) if k[0]=="x" else (90 if inn>0 else 270)),0.)      # folded back flat against the wall on the side that is free
                for y0,y1,z0,z1 in((u-32,u-29,32,146),(u+29,u+32,32,146),(u-32,u+32,143,147)): g=(face+inn*7.5,face-inn*1.2); g=(min(g),max(g)); M.box(*(((g[0],y0,z0),(g[1],y1,z1)) if k[0]=="x" else ((y0,g[0],z0),(y1,g[1],z1))),"white_paint",64)
            n=(-1. if k=="x+" else 1. if k=="x-" else 0.,-1. if k=="y+" else 1. if k=="y-" else 0.,0.); bx=lambda u0,u1,z0,z1,m,g0=0,g1=6:M.box(*(((min(face+inn*g0,face+inn*g1),u0,z0),(max(face+inn*g0,face+inn*g1),u1,z1)) if k[0]=="x" else ((u0,min(face+inn*g0,face+inn*g1),z0),(u1,max(face+inn*g0,face+inn*g1),z1))),m,160 if m=="cream_panel" else 64)
            Z=sorted({30.,176.,*[z for h_ in H for z in h_[2:]]}); runs=[]
            for z0,z1 in zip(Z,Z[1:]):
                R=[]
                for lo_,hi_ in cut:
                    x=lo_
                    for h_ in sorted(h_ for h_ in H if h_[2]<z1-.1 and h_[3]>z0+.1 and lo_<=h_[0]<hi_):
                        if h_[0]>x+.5: R.append((x,h_[0]))
                        x=max(x,h_[1])
                    if hi_>x+.5: R.append((x,hi_))
                if runs and runs[-1][2]==R: runs[-1][1]=z1
                else: runs.append([z0,z1,R])
            for z0,z1,R in runs:
                for x,y in R: e=bx(x,y,z0,z1,"cream_panel"); M.paint(e["nodeID"],"wood_orange" if z0<84 or z1<165 else "ceiling_white",96,normal=n)
            for x in glass: bx(*x,"glass_clear",2.4,3.6)
        s0,s1=q.s0,q.s1
        for x,y in([(s0,solid[0]),(solid[1],s1)] if solid else [(s0,s1)]):
            if y-x>4: q.box(x+(6 if x==s0 else 0),y-(6 if y==s1 else 0),6,q.W-6,168,176,"ceiling_white",128)
        M.count("wings hollowed"); M.__dict__.setdefault("rooms",[]).extend((q,x,y) for x,y in([(s0,solid[0]),(solid[1],s1)] if solid else [(s0,s1)]) if y-x>60); return q
    def partition(q,s,door=None,m="ceiling_white",t0=6,t1=None,wood=True):
        """wall across the wing; door=(t0,t1), or a list of centres for single doors: (t, +-1 open to that side, 2 closed)"""
        t1=t1 or q.W-6; L=door if isinstance(door,list) else []; door=None if L else door; sp=[(t0,t1)] if not door else [(t0,door[0]),(door[1],t1)]
        if L:
            sp=[]; x=t0
            for c,sw in sorted(L): sp.append((x,c-29)); x=c+29; q.box(s-4,s+4,c-29,c+29,134,168,m,128); trim(q,s,c,1); hang(q,s,c,1,sw)
            sp.append((x,t1))
        for x,y in sp:
            q.box(s-4,s+4,x,y,30,168,m,128)
            if wood: [q.box(*e,x,y,32,66,"wood_orange",96) for e in((s-5.2,s-4),(s+4,s+5.2))]
        if door: q.box(s-4,s+4,*door,132,168,m,128); [q.box(s-5.5,s+5.5,x-2,x+2,30,134,"wood_orange",96) for x in door]; q.box(s-5.5,s+5.5,door[0]-2,door[1]+2,130,134,"wood_orange",96)
    def along(q,t,a,b,doors=(),m="ceiling_white"):
        """wall running along the wing at t, from a to b, with door openings (sa,sb)"""
        x=a
        for u,v in sorted(doors): q.box(x,u,t-4,t+4,30,168,m,128); q.box(u,v,t-4,t+4,132,168,m,128); [q.box(y-2,y+2,t-5.5,t+5.5,30,134,"wood_orange",96) for y in(u,v)]; q.box(u-2,v+2,t-5.5,t+5.5,130,134,"wood_orange",96); x=v
        q.box(x,b,t-4,t+4,30,168,m,128)
    def room(q,a,b,floor,style=None,seed=1,near=1,doors=(),t0=6,t1=None,rep=96,lights=True):
        """floor, lamps and furniture between a and b"""
        t1=t1 or q.W-6; q.box(a,b,t0,t1,30,32.6,floor,rep)
        n=max(1,round((b-a)/300)); m=max(1,round((t1-t0)/230))
        if lights:
            for k in range(n):
                s=a+(b-a)*(k+.5)/n; light(q.M,(*q.f(min(s+46,b-12),(t0+t1)/2),150),max(260,min(1200,1200*(b-a)/n*(t1-t0)/140000)))      # beside the lamp, not inside its housing; weaker in small rooms
                for j in range(m): q.prop("light_trough",s,t0+(t1-t0)*(j+.5)/m,167)
        if style: (special if style in SPECIAL else furnish)(q,a,b,style,seed,near,doors)
def special(q,a,b,style,seed,near=1,doors=()):
    R=random.Random(seed); W=q.W; L=b-a; e=b if near>0 else a; f=-near; o=a if near>0 else b; S=lambda x:e+f*x; O=lambda x:o-f*x; P=q.prop; jig=lambda k:R.uniform(-k,k); turn=lambda g:q.spin0+(0 if g>0 else 180); free=lambda s,t:all(abs(s-d)>80 or t>150 for d in doors)
    def stools(s,t,dx,ys,p=.75): [P("stool_lab",s+x+jig(4),t+y+jig(4),None,R.uniform(0,360)) for x in(-dx,dx) for y in ys if R.random()<p and free(s+x,t+y)]
    if style=="science":
        board(q,e,W*.3,W*.66,f,"white"); posters(q,e+.4*f,f,((W*.72,84,48,36),(W*.12,90,44,36))); P("desk_teacher",S(62),W*.34,None,turn(f)); P("clock_wall",S(1),W*.69,150,turn(f)); n=max(1,int((L-250)/168))
        for i in range(n):
            for t in(W*.27,W*.73):
                s=S(196+i*168)
                if free(s,t): P("bench_science",s,t,None,turn(f)); stools(s,t,54,(-48,0,48))
        P("fume_cupboard",O(21),W*.78,None,turn(-f)); P("cupboard_tall",O(13),W*.52,None,turn(-f)); P("cupboard_tall",O(13),W*.52-50,None,turn(-f)); P("sink_bench",O(18),W*.22,None,turn(-f))
    elif style=="wood":
        board(q,e,W*.3,W*.62,f,"black"); n=max(1,int((L-420)/170))
        for i in range(n):
            for t in((W*.3,W*.74) if W>400 else (W*.3,W*.74)):
                s=S(150+i*170)
                if free(s,t): P("bench_wood",s+jig(4),t,None,0); P("stool_lab",s+50,t+jig(30),None,0) if R.random()<.5 else None
        for k,(m,t) in enumerate((("machine_bandsaw",.2),("machine_drill",.45),("machine_drill",.62),("machine_bandsaw",.85))): P(m,O(40),W*t,None,turn(-f))
        for k in range(3): P("cupboard_tall",O(220),W-20,None,0) if 0 else P("cupboard_tall",O(130+k*50),W-20,None,0)
        for k in range(6): s=O(22+k*3); q.box(min(s,s+1),max(s,s+1)+.6,W*.9-0,W*.9+20,33+0,120-k*9,"planks",64)
    elif style=="metal":
        board(q,e,W*.3,W*.62,f,"white"); n=max(1,int((L-640)/180))
        for i in range(n):
            for t in(W*.3,W*.72):
                s=S(160+i*180)
                if free(s,t): P("bench_metal",s,t,None,turn(f)); P("stool_lab",s+46,t+jig(34),None,0) if R.random()<.6 else None
        for k in range(4):
            if free(O(150+k*110),60): P("machine_lathe",O(150+k*110),W-36,None,0)
        for k,(m,t) in enumerate((("machine_drill",.16),("machine_drill",.32),("machine_bandsaw",.5),("machine_drill",.66))): P(m,O(36),W*t,None,turn(-f))
        P("bench_metal",O(26),W*.86,None,turn(-f)); [P("cupboard_tall",S(14),W*.86-k*50,None,turn(f)) for k in range(2)]
    elif style=="homeec":
        for k,t in enumerate((W*.27,W*.73)): P("kitchen_bay",O(17),t,None,turn(-f)); P("kitchen_bay",S(17),t,None,turn(f))
        n=max(1,int((L-300)/190))
        for i in range(n):
            s=a+L*(i+.5)/n
            for t in(W*.27,W*.72):
                if free(s,t): P("table_work",s,t,None,90); stools(s,t,0,(-46,46),.9)
        P("fridge",a+L*.2,W-26,None,0) if 0 else None; P("fridge",S(22),W*.5,None,turn(f))
    elif style=="staff":
        P("kitchenette",O(18),W*.53,None,turn(-f)); P("fridge",O(21),W*.7,None,turn(-f)); board(q,e,W*.77,W*.96,f,"pin"); posters(q,e+1.8*f,f,((W*.82,78,32,36),(W*.91,86,28,36)))       # clear of the bathroom door at t 60..146
        for s,t,g in((S(120),W*.3,90),(S(120),W*.62,-90)): P("couch_small",s,t,None,g+q.spin0-q.spin0)
        P("table_reading",S(120),W*.46,None,0); [P("armchair_lobby",S(210),W*(.34+.2*k),None,turn(f)+jig(12)) for k in range(2)]
        for k in range(2):
            s=O(150+k*130) if L>420 else O(140)
            if L<=420 and k: break
            P("table_hex",s,W*.62,None,jig(30)); [P("chair_library",s+dx*50,W*.62+dy*50,None,ang) for dx,dy,ang in((1,0,turn(-1)),(-1,0,turn(1)),(0,1,0),(0,-1,180))]
        P("bookcase_low",O(13),W*.7,None,turn(-f))
    elif style=="bath":
        n=int((L-110)/47)
        for k in range(min(n,6)): P("toilet_cubicle",a+30+k*47,W-6-39,None,0)
        P("basins_three",b-16 if near>0 else a+16,W*.34,None,turn(-near)); P("bin_small",b-24 if near>0 else a+24,W*.34+78,None,0)
    elif style=="digital": furnish(q,a,b,"computers",seed,near,doors)
SPECIAL=("science","wood","metal","homeec","staff","bath","digital")
def office(q,a,b,t0,t1,seed,side=1):
    """small office: desk with computer against the t1 wall, filing cabinet, shelves"""
    R=random.Random(seed); P=q.prop; m=(a+b)/2; P("desk_teacher",m,t1-64,None,180); P("chair_office_swivel",m+6,t1-30,None,0); P("computer_flat",m-16,t1-66,q.floor+38,180); P("cabinet_filing",a+14 if side>0 else b-14,t0+40,None,q.spin0+(0 if side>0 else 180)); P("bookcase_low",b-14 if side>0 else a+14,t1-70,None,q.spin0+(180 if side>0 else 0)); P("chair_library",m,t0+46,None,0); P("bin_small",a+20,t1-20,None,0)
def strip(q,a,b,seed):
    """two offices on the far side, entry lobby on the near side with a doorway into each classroom"""
    W=q.W; q.partition(a,[(59,-1)]); q.partition(b,[(59,1)]); t=W/2+10; m=(a+b)/2; q.along(t,a+4,b-4,((a+58,a+112),(b-112,b-58))); q.box(m-4,m+4,t+4,W-6,30,168,"ceiling_white",128)
    q.room(a+4,b-4,"carpet_brown",None,t1=t-4); q.room(a+4,m-4,"carpet_charcoal",None,t0=t+4); q.room(m+4,b-4,"carpet_charcoal",None,t0=t+4); office(q,a+4,m-4,t+4,W-6,seed,1); office(q,m+4,b-4,t+4,W-6,seed+1,-1); q.prop("bin_blue",m,t-24,None,0); q.box(m-40,m+40,t-5,t-4,70,118,"felt_blue",96); q.box(m-32,m+30,t-5.6,t-5,76,112,"posters",96)
def build(M):
    ents=lambda n:[i for i,e in M.ids.items() if e.type=="CMapEntity" and str(e["entity_properties"].get("model","")).split("/")[-1][:-5]==n]; M.tdoor=M.ids[ents("overpass_metal_door01")[0]]
    # note 1: the cover behind the office goes
    gone=[]
    for i,e in M.ids.items():
        if e.type=="CMapMesh" and M.par[i].type!="CMapEntity":
            v=M.verts(e); lo,hi=v.min(0),v.max(0)
            if lo[0]>2880 and hi[0]<4420 and lo[1]>-4310 and hi[1]<-3712 and (hi[2]>134 and lo[2]<160) and (lo[2]>130 or (hi-lo)[:2].max()<8): gone.append(i)
    M.remove(*gone); M.count("cover pieces removed",len(gone))
    # ---- A block (front, staff room) and B block (yard, library) are the same building twice, 4544 apart: the user's notes for one hold for both ----
    for dy,W_,E_ in((0,17,5421),(-4544,1255,1254)):
        for i,f,n in((W_,"x+","female"),(E_,"x-","male")):
            w=Flat(M,i,f).shell(doors=((f,-124+dy,"single"),(f,366+dy,"single")),teal=(44+dy,),solid=(1000+dy,1216+dy),plain=(f,)); strip(w,-46+dy,289+dy,1+(f=="x-")*2-dy//1000)       # plain: the courtyard face has no windows
            if n=="female": w.room(-666+dy,-50+dy,"carpet_charcoal","rows",41-dy//1000,-1,(-124+dy,)); w.room(293+dy,996+dy,"carpet_brown","groups",42-dy//1000,1,(366+dy,))
            else: w.room(-666+dy,-50+dy,"lino_grey","science",43-dy//1000,-1,(-124+dy,)); w.room(293+dy,996+dy,"lino_grey","science",44-dy//1000,1,(366+dy,))
            x=-439 if n=="female" else 1255; e=M.clone(M.tdoor); e["origin"]=(float(x),1216.8+dy,32.); e["angles"]=(0.,90.,0.); M.prop("sign_"+n,(x+62,1216.4+dy,112),90)                  # bathrooms: a door, but shut
            for u0,u1,z0,z1 in((x-34,x-29,32,146),(x+29,x+34,32,146),(x-34,x+34,143,147)): M.box((u0,1215+dy,z0),(u1,1219+dy,z1),"white_paint",64)
        # the room across the end of the courtyard: roof, carpet, plain walls (note 79)
        ids=(26,29,32,38,39,40,55,58,470,471,477,478,479) if dy==0 else (1260,1263,1265,1268,1269,1270,1272,1273,1409,1410,1414,1415,1416)
        M.paint(ids[0],"carpet_charcoal",96,maybe=True); [M.paint(i,"cream_panel",160,maybe=True) for i in ids[1:]]
        for x in(220,416,612): light(M,(x,992+dy,150)); M.prop("light_ceiling",(x,992+dy,174),90)
        M.box((112,784+dy,174.5),(720,1200+dy,175.9),"ceiling_white",128)
    r=M.clone(M.ids[1585]); o=r["origin"]; r["origin"]=(o[0],o[1]+4544,o[2]); M.paint(r["nodeID"],"roof_yellow",64,old="cream_ribbed",maybe=True)
    # ---- rest of B block: classrooms past the library end ----
    w=Flat(M,24,"y-").shell(doors=(("y-",300,"new"),("y-",530,"new"))); w.partition(416); w.room(-538,412,"carpet_charcoal","groups",45,-1,(300,)); w.room(420,1370,"carpet_charcoal","rows",46,1,(530,))
    # ---- rest of A block: digital technologies, staff room, six offices ----
    w=Flat(M,1258,"y-").shell(doors=(("y-",-360,"new"),("y-",480,"new"),("y-",720,"new"))); w.partition(-181); w.partition(600); w.room(-538,-185,"carpet_charcoal"); office(w,-538,-185,170,w.W-6,9); w.prop("couch_small",-470,60,None,w.spin0); w.room(-177,596,"carpet_charcoal","digital",51,-1,(480,)); w.room(604,1370,"carpet_charcoal","digital",52,1,(720,))
    w=Flat(M,1253,"y+").shell(doors=(("y+",976,"bay"),("y+",16,"single")),plain=("y+",)); w.partition(793,(60,146)); w.partition(306); w.room(797,1370,"carpet_brown","staff",53,1,(976,)); w.room(310,789,"lino_grey","bath",54,-1,(),rep=128)
    w.room(-538,302,"carpet_brown",None,t1=104); cs=[-538+140*k for k in range(7)]; cs[-1]=302; w.along(108,-538,302,[(c+41,c+99) for c in cs[:-1]]); [w.partition(c,None,t0=112,wood=False) for c in cs[1:-1]]
    for k,(a,b) in enumerate(zip(cs,cs[1:])): a+=4*(k>0); b-=4*(k<5); w.room(a,b,"carpet_charcoal",None,t0=112); hang(w,(a+b)/2,108,0,1) if k%2 else None; office(w,a,b,112,w.W-6,20+k,1 if k%2 else -1)
    # ---- red-roofed building ----
    w=Flat(M,911,"y+").shell(doors=(("y+",3056,"single"),("y+",2896,"single"),("y-",2096,"single"),("y-",3696,"single"))); w.partition(2976); w.partition(3780,[(122,1),(337,1)])
    w.room(2022,2972,"carpet_charcoal","rows",55,-1,(2896,)); sweep(M,2030,2180,-3712,-3600); w.room(2980,3776,"lino_terracotta","homeec",56,-1,(3056,)); sweep(M,3690,3776,-3712,-3328); w.prop("kitchen_bay",3759,230,None,w.spin0+180)
    w.along(289,3784,3930); w.room(3784,3930,"lino_terracotta",None,t1=285); w.room(3784,3930,"carpet_charcoal",None,t0=293)
    for k in range(3): w.prop("cupboard_tall",3915,40+k*52,None,w.spin0+180)
    for k,(n,s,t) in enumerate((("box_food",3880,230),("box_stack",3890,262),("box_card",3810,262),("fridge",3806,30))): w.prop(n,s,t,None,k*25 if n!="fridge" else w.spin0)
    w.prop("desk_small",3905,336,None,w.spin0+180); w.prop("chair_office_swivel",3880,336,None,w.spin0); w.prop("cabinet_filing",3912,306,None,w.spin0+180); w.prop("computer_flat",3905,336,w.floor+36,w.spin0+180)
    for x,n in((2096,"stairs"),(3696,"stairs")):                                                                # steps up to the two street-side doors (notes 39 and 45)
        M.box((x-46,-3752,-4),(x+46,-3712,32),"concrete_agg",128); [M.box((x-46,-3766-14*k,-4),(x+46,-3752-14*k,24-8*k),"concrete_agg",128) for k in range(3)]
        for q in(-44,41): M.box((x+q,-3750,32),(x+q+3,-3747,66),"painted_red",64); M.box((x+q,-3794,0),(x+q+3,-3791,36),"painted_red",64); M.beam((x+q+1.5,-3713,66),(x+q+1.5,-3749,66),3,3,"painted_red"); M.beam((x+q+1.5,-3749,66),(x+q+1.5,-3793,36),3,3,"painted_red")
    w=Flat(M,913,"x+").shell(doors=(("x+",-2964,"single"),),teal=(),solid=(-2524,-1631)); w.room(-3194,-2524,"lino_grey","art",57,-1,(-2964,))
    w=Flat(M,912,"x-").shell(); w.room(-3194,-1637,"concrete_agg","metal",58,-1,(-2751,-2860),rep=128)
    w=Flat(M,917,"y-").shell(doors=(("y-",2350,"new"),("y-",3300,"new"))); w.room(2114,3930,"concrete_agg","wood",59,-1,(2350,3300),rep=128)
    west(M); backstage(M); compound(M); changing(M); band(M)
class Low(Flat):
    """a room on the ground (floor near 0): everything furnish() puts at floor height 32 is moved down 30"""
    def __init__(q,M,a,b,c,d): q.a,q.b,q.c,q.d=a,b,c,d; Wing.__init__(q,M,lambda s,t:(b-t,s),b-a,0,184,176)
    def box(q,s0,s1,t0,t1,z0,z1,m,rep=128): return Wing.box(q,s0,s1,t0,t1,z0-30,z1-30,m,rep)
    def prop(q,n,s,t,z=None,turn=0): return q.M.prop(n,(*q.f(s,t),(q.floor if z is None else z)-30),(q.yaw0+turn)%360)
    def hut(q,holes,top=180,back=()):
        """four weatherboard walls; holes in the front wall: (s0,s1,z0,z1,kind)"""
        c,d,W=q.c,q.d,q.W; x=c
        for s0,s1,z0,z1,k in sorted(holes):
            q.box(x,s0,0,8,26,top,"siding",128)
            if z0>31: q.box(s0,s1,0,8,26,z0,"siding",128)
            q.box(s0,s1,0,8,z1,top,"siding",128); x=s1
            if k=="win": q.box(s0,s1,3,4.2,z0,z1,"glass_clear",64); [q.box(*e,-1.5,8.5,*z,"white_paint",64) for e,z in(((s0-3,s1+3),(z0-4,z0)),((s0-3,s1+3),(z1,z1+4)),((s0-3,s0),(z0,z1)),((s1,s1+3),(z0,z1)),(((s0+s1)/2-1.5,(s0+s1)/2+1.5),(z0,z1)))]
            else: [q.box(*e,-1.5,9.5,*z,"white_paint",64) for e,z in(((s0-4,s0),(z0,z1)),((s1,s1+4),(z0,z1)),((s0-4,s1+4),(z1,z1+4)))]; e_=q.prop("door_single",s0-2,8+28,32,270); door_rec(q.M,e_,(*q.f(s0+1,4),32),wdir(q,1,0),wdir(q,0,1),"single"); q.box(s0-20,s1+20,-44,0,26,32.6,"concrete_agg",128)
        q.box(x,d,0,8,26,top,"siding",128); x=c
        for s in sorted(back):                                                       # doors in the far wall, standing open into the room
            q.box(x,s-29,W-8,W,26,top,"siding",128); q.box(s-29,s+29,W-8,W,144,top,"siding",128); x=s+29; [q.box(*e,W-9.5,W+1.5,*z,"white_paint",64) for e,z in(((s-33,s-29),(30,144)),((s+29,s+33),(30,144)),((s-33,s+33),(144,148)))]; e_=q.prop("door_single",s-31,W-36,32,q.spin0); door_rec(q.M,e_,(*q.f(s-28,W-4),32),wdir(q,1,0),wdir(q,0,-1),"single"); q.box(s-50,s+50,W,W+46,26,32.6,"concrete_agg",128)
        q.box(x,d,W-8,W,26,top,"siding",128); q.box(c,c+8,8,W-8,26,top,"siding",128); q.box(d-8,d,8,W-8,26,top,"siding",128)
        for e in((c+8,d-8,8,9),(c+8,d-8,W-9,W-8),(c+8,c+9,9,W-9),(d-9,d-8,9,W-9)):
            if e[2]==8:                                                              # lining on the window wall, in pieces between the openings
                x=c+8
                for s0,s1,z0,z1,k in sorted(holes): q.box(x,s0-4,8,9,32,176,"cream_panel",160); x=s1+4
                q.box(x,d-8,8,9,32,176,"cream_panel",160)
            elif e[2]==W-9 and back:
                x=c+8
                for s in sorted(back): q.box(x,s-33,W-9,W-8,32,176,"cream_panel",160); x=s+33
                q.box(x,d-8,W-9,W-8,32,176,"cream_panel",160)
            else: q.box(*e,32,176,"cream_panel",160)
        q.box(c,d,0,W,174,180.5,"ceiling_white",128)
    def lamps(q,a,b,t0,t1):
        n=max(1,round((b-a)/300))
        for k in range(n): s=a+(b-a)*(k+.5)/n; light(q.M,(*q.f(s,(t0+t1)/2),122)); q.prop("light_ceiling",s,(t0+t1)/2,173.5)
def west(M):
    """notes 22 to 24: the two blocks by the car park lane. Roofs stay; the closed boxes become rooms"""
    gone=[]
    for i,e in M.ids.items():
        if e.type=="CMapMesh" and M.par[i].type!="CMapEntity":
            v=M.verts(e); lo,hi=v.min(0),v.max(0)
            if lo[0]>-2935 and hi[0]<-2440 and lo[1]>-3412 and hi[1]<-2100 and 20<hi[2]<=152: gone.append(i)
    M.remove(*gone)
    w=Low(M,-2915,-2457,-3399,-2637); win=lambda y:(y-42,y+42,98,146,"win")
    w.hut([win(-3324),win(-3158),win(-3024),win(-2890),win(-2740)],back=[-3185]); W=w.W; w.partition(-3244,[(89,1),(286,1)],"cream_panel"); w.box(-3391,-3248,W/2-4,W/2+4,30,174,"cream_panel"); w.box(-3250,-3238,W/2+40,W/2+96,30,134,"wood_orange",96) if 0 else None
    w.box(-3391,-2645,8,W-8,30,32.6,"carpet_charcoal",96); w.lamps(-3240,-2645,8,W-8); w.lamps(-3391,-3248,8,W/2); w.lamps(-3391,-3248,W/2,W-8); furnish(w,-3240,-2646,"rows",61,1); sweep(M,-2912,-2800,-3240,-3110); office(w,-3390,-3248,10,W/2-4,62,1); office(w,-3390,-3248,W/2+4,W-10,63,1)
    w=Low(M,-2915,-2457,-2555,-2113); w.hut([win(-2470),win(-2335),win(-2200)],back=[-2435]); w.box(-2547,-2121,8,W-8,30,32.6,"carpet_brown",96); w.lamps(-2547,-2121,8,W-8); furnish(w,-2546,-2122,"rows",64,1); sweep(M,-2912,-2800,-2500,-2370)
def backstage(M):
    """note 21: behind the stage. Plain floor, dark walls, racks of chairs and stored furniture"""
    M.paint(2959,"planks",128); P=lambda n,x,y,yaw,z=0:M.prop(n,(x,y,z),yaw)
    for y0,y1 in((-1168,368),): M.box((-2896,y0,1.6),(-2894.6,y1,200),"cream_panel",160)
    M.box((-2894,-1168,1.6),(-2644,-1166.6,200),"cream_panel",160)
    for y in(-840,-400,40): e=light(M,(-2770,y,300)); e["entity_properties"]["brightness_lumens"]="1600"; e["entity_properties"]["range"]="700"; M.prop("light_pendant",(-2770,y,300),0); M.beam((-2770,y,340),(-2770,y,396),1.2,1.2,"dark_metal")
    for k in range(4): P("chair_stack_blue" if k%3 else "chair_stack_black",-2868,-950+k*50,k*13)
    for k in range(5): P("table_long_a" if 0 else "table_white",-2862,-740+k*12,90)
    P("piano_upright",-2862,-540,0); P("cupboard_tall",-2876,-400,0); P("cupboard_tall",-2876,-350,0); P("couch_small",-2850,-190,0); P("armchair_lobby",-2830,-80,20); P("box_stack",-2860,40,10); P("box_big",-2856,130,0); P("box_card",-2800,150,30); P("rail_bench",-2690,-1060,90) if 0 else None; P("wheelie_bin_green",-2690,320,180)
    for k in range(4): M.box((-2890+k*7,200,1.6),(-2885+k*7,340,150-k*14),("ply_honey","black" if 0 else "felt_black","canvas_cream","ply_honey")[k],96)      # flats leaning on the wall
def compound(M):
    """the open-topped walls between the canteen and the hall: the aerial shows a white gable and a lower grey lean-to over them"""
    ids=[i for i,e in M.ids.items() if e.type=="CMapMesh" and M.par[i].type!="CMapEntity" and any("woodsiding_ext_05" in m for m in e["meshData"]["materials"]) and (lambda v:v.min(0)[0]>-2920 and v.max(0)[0]<-2010 and v.min(0)[1]>-2010 and v.max(0)[1]<-1180 and v.max(0)[2]<130)(M.verts(e))]
    for i in ids: M.paint(i,"siding",128,maybe=True)
    w=Wing(M,lambda s,t:(-2260-t,s),664,0); W=664; top=196
    for T in(lambda t:t,lambda t:W-t): w.sheet([(T(0),128),(T(W/2),top-7),(T(W/2),top),(T(0),135)],-2016,-1186,["cream_ribbed","cream_ribbed","cream_ribbed","white_paint","white_paint"],64)
    w.sheet([(12,128),(W-12,128),(W/2,top-8)],-2004,-1996,["siding"]*4,128)
    v=[(x,y,z+q) for q in(0,5) for x,y,z in((-2290,-1864,146),(-2008,-1864,124),(-2008,-1304,124),(-2290,-1304,146))]; M.poly(v,[[3,2,1,0],[4,5,6,7],[0,1,5,4],[2,3,7,6],[1,2,6,5],[3,0,4,7]],["corrugated_grey"]*6,64)
    [M.paint(i,"lino_grey",128) for i in(2945,2961)]      # repainted, not covered: the Terrorist spawns stand exactly on this floor
    for x,y in((-2690,-1860),(-2690,-1460),(-2400,-1860),(-2400,-1460),(-2150,-1730),(-2150,-1450)): light(M,(x,y,122)); M.prop("light_ceiling",(x,y,127 if x<-2300 else 134),0)
def changing(M):
    """the user: "split into boys and girls changing rooms". Boys towards the car park, girls towards the hall; the two closed cells beside the passage become their toilets.
       The dividing wall stands where TF2's spawn room already had a pier between its two doors (add_koth.py), and benches keep clear of its lockers"""
    sd=lambda a,b,m="siding":M.box(a,b,m,128); X0,X1=-2480,-2464
    for y0,y1 in((-1796,-1764),(-1636,-1536),(-1408,-1376)): sd((X0,y0,0),(X1,y1,128))
    sd((X0,-2004,128),(X1,-1184,162))
    w=Wing(M,lambda s,t:(-2260-t,s),664,0); w.sheet([(212,0),(636,0),(636,132),(332,187),(212,165)],-1594,-1586,["cream_panel"]*5,160)
    for n,ys in(("boys",(-1764,-1636)),("girls",(-1536,-1408))):
        for y in ys: sd((X0-1.5,y-3,0),(X1+1.5,y+3,128),"white_paint")
        sd((X0-1.5,ys[0],122),(X1+1.5,ys[1],128),"white_paint"); M.prop("sign_"+n,(X1+.2,sum(ys)/2,144),0)
    # benches: x-2896 is the outer wall, TF2 lockers stand there at y -1860 and -1310
    B=lambda x,y,yaw:M.prop("bench_changing",(x,y,0),yaw)
    for y in(-1740,-1655+0): pass
    for x in(-2810,-2680,-2550): B(x,-1978,90); B(x,-1194,270)
    for x in(-2810,-2680,-2550): B(x,-1603,270); B(x,-1577,90)
    B(-2886,-1726,0); B(-2886,-1448,0)
    for y in(-1900,-1280): M.prop("bin_small",(-2500,y,0),0)
    # spawns that stood where the wall and benches are now: moved a little inside the same room
    for i,o in{1839:(-2600,-1800),1838:(-2619,-1480),1848:(-2780,-1470),1840:(-2637,-1672),1847:(-2694,-1500),9064:(-2540,-1700)}.items(): M.ids[i]["origin"]=(float(o[0]),float(o[1]),M.ids[i]["origin"][2]); M.count("spawns moved")
    # bathrooms beside the passage: closed off (note 71), with shut doors
    M.paint(1755,"siding",128,maybe=True)
    for y,n in((-1800,"male"),(-1390,"female")): M.prop("door_single",(-2288.6,y,0),180); M.prop("sign_"+n,(-2288.4,y,125),180)
    # glazed doors where the user's low opening into the hall was (note 72)
    e=M.prop("room_doors",(-2376,-1182,0),270); e["scales"]=(1.,1.,.84)
    sports(M)
def sports(M):
    """notes 75 to 78: offices partitioned off the end of backstage, a door to the hall and one to the field"""
    y0,y1,h=-1168,-984,140; bx=lambda a,b,m="ceiling_white",q=128:M.box(a,b,m,q)
    gone=[i for i,e in M.ids.items() if e.type=="CMapMesh" and any("shared/cream_panel" in m for m in e["meshData"]["materials"]) and (lambda v:v.min(0)[0]>-2897 and v.max(0)[0]<-2640 and v.min(0)[1]>-1170 and v.max(0)[1]<370 and v.max(0)[2]<205 and v.min(0)[2]<3)(M.verts(e))]; M.remove(*gone,3157)
    old=list(M.ids[3135]["meshData"]["materials"]); M.remove(3135)
    for a,b,z0,z1 in((-1184,-1100,0,396),(-1042,368,0,396),(-1100,-1042,112,396)): bx((-2912,a,z0),(-2896,b,z1),"cream_panel",160)
    for a,b,z0,z1 in((-1168,-1118,0,128),(-1060,-944,0,128),(-1118,-1060,112,128)): bx((-2480,a,z0),(-2464,b,z1),"cream_panel",160)
    for x0,x1,y in((-2914,-2894,-1071),(-2482,-2462,-1089)):
        for q in(-31,29): bx((x0,y+q,0),(x1,y+q+2,114),"white_paint",64)
        bx((x0,y-31,112),(x1,y+31,114),"white_paint",64)
    M.prop("door_single",(-2862,-1098,0),90); M.prop("door_single",(-2514,-1116,0),90); M.box((-2960,-1120,-4),(-2912,-1022,.6),"concrete_agg",128)
    bx((-2896,y1-8,0),(-2480,y1,h)); bx((-2896,y0,h),(-2480,y1,h+6)); bx((-2694,y0,0),(-2686,-1105,h)); bx((-2694,-1047,0),(-2686,y1-8,h)); bx((-2694,-1105,104),(-2686,-1047,h)); bx((-2896,y0,.2),(-2480,y1-8,1),"carpet_charcoal",96)
    for x in(-2790,-2586): light(M,(x+30,-1080,128),320); M.prop("light_ceiling",(x,-1080,h-1),90)
    M.ids[9076]["origin"]=(-2737.,-780.,0.); M.count("spawns moved")                                    # a spawn stood where the office is now
    P=lambda n,x,y,yaw,z=1:M.prop(n,(x,y,z),yaw)
    for x,s in((-2740,1),(-2560,-1)): P("desk_teacher",x,-1030,270); P("chair_office_swivel",x,-1008,270); P("computer_flat",x-14,-1030,270-180,39)
    P("cabinet_filing",-2830,-1152,90); P("cupboard_tall",-2760,-1152,90); P("cupboard_tall",-2620,-1152,90); P("cabinet_filing",-2570,-1152,90); P("box_stack",-2840,-1010,20); P("bookcase_low",-2660,-1152,90) if 0 else None
def band(M):
    """the user: a music and band practice room. The timber-floored room has their doorways (hall, backstage, outside); the long room beside it had none, so it becomes its practice and instrument store"""
    P=lambda n,x,y,yaw,z=0:M.prop(n,(x,y,z),yaw); bx=lambda a,b,m,q=96:M.box(a,b,m,q)
    mt=list(M.ids[3149]["meshData"]["materials"]); M.remove(3149)
    for a,b in(((-3340,368,0),(-3164,384,128)),((-3096,368,0),(-2600,384,128)),((-3164,368,112),(-3096,384,128))): bx(a,b,"cream_panel",160)
    for x in(-3164,-3096): bx((x-2,366.5,0),(x+2,385.5,114),"wood_orange")
    bx((-3166,366.5,112),(-3094,385.5,116),"wood_orange")
    for x,y in((-3180,540),(-3180,790),(-2900,540),(-2900,790),(-2620,540),(-2620,790),(-3130,-800),(-3130,-500),(-3130,-200),(-3130,100)):
        e=light(M,(x+46,y,205)); e["entity_properties"]["brightness_lumens"]="1500"; e["entity_properties"]["range"]="700"; P("light_trough",x,y,90,254)
    # ---- main room: conductor near the hall side, players in arcs, drums and amplifiers at the far end ----
    cx,cy=-2700,664
    for R,n in((150,5),(235,7),(320,9)):
        for k in range(n):
            g=math.radians(180-58+116*k/(n-1)); x,y=cx+math.cos(g)*R,cy+math.sin(g)*R*1.02
            if not 420<y<912: continue
            yaw=math.degrees(math.atan2(cy-y,cx-x)); P("chair_blue",x,y,yaw)
            if (k+n)%2==0: P("music_stand",x+math.cos(math.radians(yaw))*38,y+math.sin(math.radians(yaw))*38,yaw+180)
    P("music_stand",cx-20,cy,0); P("drum_kit",-3190,664,0); P("amp_guitar",-3268,540,8); P("amp_guitar",-3268,790,-8); P("guitar_rack",-3290,460,0); P("keyboard_piano",-3230,900,270); P("piano_upright",-2860,412,90); P("chair_blue",-2860,462,270)
    for x in(-3080,-2960,-2840,-2720): bx((x-44,940,66),(x+44,944,170),"felt_blue" if x%240 else "carpet_brown")                             # sound panels
    for y in(470,600,730,860): bx((-3340,y-44,66),(-3336,y+44,170),"carpet_brown" if y%260==210 else "felt_blue")
    bx((-2478-2,690,64),(-2476-3,790,124),"laminate_white"); P("clock_wall",-2482,740,180,150)
    # ---- long room: practice corner and instrument store ----
    M.paint(2960,"carpet_charcoal",96)
    for a,b in(((-2913.4,-944,0),(-2912,368,256)),((-3340,-944,0),(-3338.6,368,256)),((-3340,-944,0),(-2912,-942.6,256))): bx(a,b,"cream_panel",160)
    P("drum_kit",-3240,150,0); P("amp_guitar",-3300,40,0); P("amp_guitar",-3300,260,0); P("guitar_rack",-3316,-80,0); P("keyboard_piano",-2950,120,180); P("chair_blue",-3000,120,0)
    for x,y,g in((-3090,230,200),(-3070,60,160),(-3010,250,220)): P("chair_blue",x,y,g); P("music_stand",x+40*math.cos(math.radians(g)),y+40*math.sin(math.radians(g)),g+180)
    for k in range(6): P("cupboard_tall",-3316,-900+k*52,0)
    for k in range(4): P("cupboard_tall",-2936,-900+k*52,180)
    for k in range(3): P("chair_stack_blue",-2946,-620+k*54,180)
    P("piano_upright",-2940,-380,180); P("box_stack",-3290,-500,20); P("box_card",-3230,-470,50); P("amp_guitar",-3310,-400,0); P("amp_guitar",-3310,-360,0); P("guitar_rack",-2940,-240,180); [P("music_stand",-3290+k*13,-300+k*9,k*40) for k in range(4)]; P("bin_small",-2940,320,0)
