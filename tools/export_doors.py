"""python export_doors.py   writes notes_page/plan.json: every doorway and every wall line of the_school.vmap, for the Door tool on the notes page.
   doors: [x, y, axis the wall runs along (0=x, 1=y), width, 1 if you can walk through]   walls: [axis, position across, from, to]"""
import json; from vmapedit import *; from paths import *
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); B=[]
for i,e in M.ids.items():
    if e.type!="CMapMesh" or any("tools" in m or "glass_clear" in m for m in e["meshData"]["materials"]) or M.par[i].type=="CMapEntity" and M.par[i]["entity_properties"].get("classname","").startswith(("func_bomb","func_buy","trigger")): continue
    v=M.verts(e); a,b=v.min(0),v.max(0); B.append((a,b))
A=np.array([x[0] for x in B]); Z=np.array([x[1] for x in B]); inside=lambda p:((A<p-.01)&(Z>p+.01)).all(1).any(); D=[]
def add(x,y,ax,w,go):
    for d in D:
        if d[2]==ax and abs(d[0]-x)<40 and abs(d[1]-y)<40: d[3]=max(d[3],w); d[4]=max(d[4],go); return
    D.append([round(float(x)),round(float(y)),ax,round(float(w)),go])
for a,b in B:                                                                            # a short piece of wall high up with nothing under it is the head of a doorway
    s=b-a; ax=0 if s[0]>s[1] else 1; L=s[ax]; T=s[1-ax]
    if 84<=a[2]<=146 and 5<=T<=26 and 44<=L<=165 and s[2]>=4:
        c=(a+b)/2
        if not any(inside(np.array((c[0],c[1],a[2]-h))) for h in(30,50,62)) and any(inside(np.array((*(c[:2]+(np.eye(2)[ax]*(L/2+10)*k)),a[2]-40))) for k in(-1,1)): add(c[0],c[1],ax,L,1)
for i,e in M.ids.items():
    if e.type!="CMapEntity": continue
    m=str(e["entity_properties"].get("model","")).split("/")[-1][:-5]; o=e["origin"]; y=round(e["angles"][1])%180
    w={"open_bay_door":(118,1),"open_bay166_door":(118,1),"library_doors":(110,1),"hall_doors_wide":(134,1),"hall_doors_narrow":(91,1),"library_doors_frame":(110,1),"hall_doors_wide_frame":(134,1),"hall_doors_narrow_frame":(91,1),"room_doors_frame":(110,1),"wall_bay_door":(60,0),"wall_bay_glassdoor_l":(60,0),"wall_bay_glassdoor_r":(60,0),"wall_bay_porch":(80,0),"metal_door_003_low":(56,0),"door_leaf_wide":(60,0)}.get(m)
    if w and y in(0,90) and (m!="metal_door_003_low" or o[2]>30): add(o[0],o[1],1 if y==0 else 0,*w)
W=set()
for a,b in B:
    s=b-a; ax=0 if s[0]>s[1] else 1; L,T=s[ax],s[1-ax]
    if a[2]>70 or b[2]<80 or L<40: continue                                             # 80: window walls only reach the sill in one piece
    if T<=26: W.add((ax,round(float((a+b)[1-ax]/2)),round(float(a[ax])),round(float(b[ax]))))
    elif T>80 and b[2]<420 and max(s[0],s[1])<3000:                                   # solid block: its four faces
        for q in(0,1): [W.add((q,round(float(p)),round(float(a[q])),round(float(b[q])))) for p in(a[1-q],b[1-q])]
S=[]                                                                                    # join pieces of the same wall
for k in sorted({(w[0],w[1]) for w in W}):
    r=sorted((w[2],w[3]) for w in W if w[:2]==k); c=list(r[0])
    for p,q in r[1:]:
        if p<=c[1]+170: c[1]=max(c[1],q)
        else: S.append([*k,*c]); c=[p,q]
    S.append([*k,*c])
json.dump(dict(doors=D,walls=S),open(f"{ROOT}/notes_page/plan.json","w"),separators=(",",":")); print("doors",len(D),"walls",len(S))
