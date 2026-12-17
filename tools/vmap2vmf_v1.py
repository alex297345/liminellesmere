"""CS2 .vmap -> TF2 greybox .vmf.  usage: vmap2vmf.py in.vmap out.vmf   (needs bounds.json from bounds.py)"""
import sys, json, glob, re
from vmapgeo import *
from scipy.spatial import ConvexHull
SRC,OUT=sys.argv[1:3]
TF="F:/SteamLibrary/steamapps/common/Team Fortress 2/"
# ---------- materials: first regex that matches the CS2 material wins ----------
MATS=[(r"toolsskybox","TOOLS/TOOLSSKYBOX"),(r"wild_grass|woodchip","NATURE/GRASS_01"),(r"dirt_ground|portgravel","NATURE/DIRTGROUND001"),
(r"pipe_metal01a","NATURE/DIRTGROUND001"),(r"baggage_concrete|concrete|conc_d2|sidewalk|cement","CONCRETE/CONCRETEFLOOR003"),(r"cobblestone","CONCRETE/CONCRETEFLOOR008A"),
(r"siding","WOOD/WOOD_WALL002"),(r"italy_roof","METAL/METALROOF005A"),(r"train_s2/roof|corrugated|ground_plate|metal","METAL/METALROOF002A"),
(r"carpet","CONCRETE/FLOOR_CARPET001"),(r"ceiling","PLASTER/PLASTERCEILING003A"),(r"shop_front|plaster|wall\.vmat|reflectivity_90|white","PLASTER/PLASTERWALL003A"),
(r"brick|cinder","BRICK/BRICKWALL001"),(r"wood|plank","WOOD/WOOD_FLOOR001"),(r".","DEV/DEV_MEASUREGENERIC01B")]
def tfmat(m): return next(t for r,t in MATS if re.search(r,m))
# ---------- brushes ----------
def clean(p):
    p=np.round(p,3); r=np.round(p); return np.where(np.abs(p-r)<.03,r,p)
def hull(pts, faces=()):
    """convex brush from points; faces=[(unit normal, offset, material)] picks each side's material"""
    pts=np.unique(clean(np.asarray(pts,float)),axis=0)
    try: h=ConvexHull(pts)
    except Exception: return None
    if h.volume<8: return None
    eq=[]
    for e in h.equations:
        if not any(np.dot(e[:3],q[:3])>.99999 and abs(e[3]-q[3])<.06 for q in eq): eq.append(e)
    sides=[]
    for e in eq:
        n,d=e[:3],-e[3]; on=pts[np.abs(pts@n-d)<.07]
        if len(on)<3: return None
        c=on.mean(0); u=on[np.argmax(np.linalg.norm(on-c,axis=1))]-c; u/=np.linalg.norm(u); w=np.cross(n,u)
        on=on[np.argsort(np.arctan2((on-c)@w,(on-c)@u))]                     # CCW from outside
        best=max(((np.linalg.norm(np.cross(on[j]-on[i],on[k]-on[i])),i,j,k) for i in range(len(on)) for j in range(i+1,len(on)) for k in range(j+1,len(on))))
        if best[0]<.5: continue
        a,b,c3=on[best[1]],on[best[2]],on[best[3]]
        ar=sum(np.linalg.norm(np.cross(on[i]-on[0],on[i+1]-on[0])) for i in range(1,len(on)-1))/2
        mat=max(((np.dot(n,f[0])-min(abs(f[1]-d),50)/100,f[2]) for f in faces),default=(0,None))
        sides.append(dict(p=(c3,b,a),n=n,area=ar,mat=mat[1] if mat[0]>.7 else None))
    if len(sides)<4: return None
    return dict(sides=sides,mn=pts.min(0),mx=pts.max(0),vol=h.volume)
def clip(poly,n,d,eps=1e-4):
    s=poly@n-d; f,b=[],[]
    for i in range(len(poly)):
        j=(i+1)%len(poly)
        if s[i]>=-eps: f.append(poly[i])
        if s[i]<=eps: b.append(poly[i])
        if (s[i]>eps and s[j]<-eps) or (s[i]<-eps and s[j]>eps):
            x=poly[i]+(poly[j]-poly[i])*(s[i]/(s[i]-s[j])); f.append(x); b.append(x)
    return np.array(f).reshape(-1,3),np.array(b).reshape(-1,3)
def parea(p): return np.linalg.norm(sum((np.cross(p[i]-p[0],p[i+1]-p[0]) for i in range(1,len(p)-1)),np.zeros(3)))/2 if len(p)>2 else 0
def winding(q,tris):
    a,b,c=tris[:,0]-q,tris[:,1]-q,tris[:,2]-q; la,lb,lc=(np.linalg.norm(x,axis=1) for x in(a,b,c))
    return np.arctan2((a*np.cross(b,c)).sum(1),la*lb*lc+(a*b).sum(1)*lc+(b*c).sum(1)*la+(a*c).sum(1)*lb).sum()/(2*np.pi)
def decompose(v,c):
    """split a closed concave solid along its own face planes into convex point sets"""
    polys=[]
    for l,_ in c:
        n=normal(v,l); a=np.linalg.norm(n)
        if a<1e-3: continue
        if np.ptp(v[l]@(n/a))>.05: polys+=[v[[l[0],l[i],l[i+1]]] for i in range(1,len(l)-1)]
        else: polys.append(v[l])
    tris=np.array([[p[0],p[i],p[i+1]] for p in polys for i in range(1,len(p)-1)])
    u=np.concatenate(polys); mn,mx=u.min(0)-1,u.max(0)+1
    def box():
        o=[]
        for ax in range(3):
            for s,val in((1,mx[ax]),(-1,mn[ax])):
                n=np.zeros(3); n[ax]=s; i,j=[k for k in range(3) if k!=ax]; q=[]
                for x,y in((0,0),(1,0),(1,1),(0,1)):
                    p=np.zeros(3); p[ax]=val; p[i]=(mn,mx)[x][i]; p[j]=(mn,mx)[y][j]; q.append(p)
                o.append(np.array(q))
        return o
    out=[]; budget=[4000]
    def rec(cell,ps):
        budget[0]-=1
        if budget[0]<0: raise RuntimeError("too complex")
        pts=np.concatenate(cell); best=None
        for p in ps:
            n=normal(p,list(range(len(p)))); a=np.linalg.norm(n)
            if a<.05: continue
            n=n/a; d=(p@n).mean(); s=pts@n-d
            if s.max()<.05 or s.min()>-.05: continue
            splits=sum(1 for q in ps if (q@n-d).max()>.05 and (q@n-d).min()<-.05)
            k=(splits,-a)
            if best is None or k<best[0]: best=(k,n,d)
        if best is None:
            if winding(pts.mean(0) if len(pts) else pts,tris)>.5: out.append(pts)
            return
        _,n,d=best; sides=[[],[]]; psd=[[],[]]; cut=[]
        for q in cell:
            for i,h in enumerate(clip(q,n,d)):
                if parea(h)>1e-6: sides[i].append(h)
            s=q@n-d
            cut+= [x for h in clip(q,n,d) for x in h if abs(x@n-d)<1e-3]
        cut=np.unique(np.round(cut,5),axis=0)
        if len(cut)>=3:
            cc=cut.mean(0); r=max((x-cc for x in cut),key=np.linalg.norm); r=r/np.linalg.norm(r); w=np.cross(n,r)
            cap=cut[np.argsort(np.arctan2((cut-cc)@w,(cut-cc)@r))]; sides[0].append(cap); sides[1].append(cap)
        for q in ps:
            for i,h in enumerate(clip(q,n,d)):
                if parea(h)>.02 and np.abs(h@n-d).max()>.05: psd[i].append(h)
        for i in(0,1):
            if len(sides[i])>=4: rec(sides[i],psd[i])
    rec(box(),polys); return out
# ---------- read ----------
els=load(SRC); world=next(e for e in els if e.type=="CMapWorld"); rep=collections.Counter(); notes=[]
W,D=[],[]; props=[]; ents=[]; srcvol=dstvol=0
for n,ps in walk(world):
    k=cls(n)
    if n.type=="CMapMesh":
        if any(cls(q).startswith("func_") for q in ps): continue
        v,fs=mesh(n)
        if any("toolsskybox" in m for _,m in fs): rep["sky enclosure replaced"]+=1; continue
        if all("tools/toolstrigger" in m for _,m in fs): continue
        for c in components(fs):
            kind,vol=classify(v,c); F=[]
            for l,m in c:
                q=normal(v,l); a=np.linalg.norm(q)
                if a>1e-3: F.append((q/a,(v[l]@(q/a)).mean(),tfmat(m)))
            if kind in("convex","flat"): P=[v[sorted({i for l,_ in c for i in l})]]
            elif kind=="concave":
                try: P=decompose(v,c)
                except RuntimeError: notes.append(f"mesh {n['nodeID']}: too complex, skipped"); rep["skipped"]+=1; continue
                got=sum(ConvexHull(p).volume for p in P if len(p)>3)
                if abs(got-vol)>max(.01*vol,16): notes.append(f"mesh {n['nodeID']}: split volume {got:.0f} vs {vol:.0f}")
                rep["concave split"]+=1
            else:                                                            # open sheet: give each face thickness
                P=[]
                for l,m in c:
                    q=normal(v,l); a=np.linalg.norm(q)
                    if a>1: P.append(np.concatenate([v[l],v[l]-q/a*2]))
                rep["sheet thickened"]+=1
            bad=0
            for p in P:
                b=hull(p,F)
                if b is None: bad+=1; continue
                b["id"]=n["nodeID"]; e=b["mx"]-b["mn"]
                axial=all(max(abs(s["n"]))>.9999 for s in b["sides"])
                big=axial and min(e)>=8 and sorted(e)[1]>=96 and sorted(e)[2]>=192
                (W if big else D).append(b); rep["brushes"]+=1
            if bad: notes.append(f"mesh {n['nodeID']}: {bad} sliver piece(s) dropped near {np.round(v.mean(0)).tolist()}")
    elif n.type=="CMapStaticOverlay": rep["overlays (decals) not converted"]+=1
    elif k.startswith("prop_"): props.append(n)
    elif k: ents.append(n)
# ---------- prop stand-ins ----------
BB=json.load(open("bounds.json")); S=[]; PL=collections.defaultdict(list); SKIP=re.compile(r"weed|grass/|clover|davidii|barberry|huckleberry|glass|window|light|umbrella|food|book_|books|exit_sign|/plants?/")
for n in props:
    m=n["entity_properties"]["model"]; o=np.array(n["origin"]); PL[m].append([round(x,1) for x in n["origin"]]+[round(n["angles"][1])])
    if m not in BB or (SKIP.search(m) and "bookshelf" not in m) or n["entity_properties"]["classname"]=="prop_door_rotating": rep["props listed only"]+=1; continue
    a,b=(np.array(x)*np.array(n["scales"]) for x in BB[m]); tree="tree" in m
    if tree: a,b=np.array([-10,-10,a[2]]),np.array([10,10,b[2]])
    e=b-a
    if e[2]<20 or sorted(e)[1]<16 and sorted(e)[2]<40: rep["props listed only"]+=1; continue
    pad=np.maximum(0,2-e)/2; a,b=a-pad,b+pad
    q=np.array([[x,y,z] for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])])@rot(n["angles"]).T+o
    h=hull(q)
    if h: h["mat"]="NATURE/GRASS_01" if "hedge" in m else "WOOD/WOOD_BEAM01" if tree else "DEV/DEV_MEASUREGENERIC01"; S.append(h); rep["prop stand-ins"]+=1
# ---------- shell ----------
mn=np.array([-10768.,-6004,-8]); mx=np.array([5796.,12364,1536]); T=16; shell=[]
for ax in range(3):
    for s in(0,1):
        a,b=mn-T,mx+T
        if s: a[ax]=mx[ax]
        else: b[ax]=mn[ax]
        h=hull([[x,y,z] for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]); floor=ax==2 and not s
        h["mat"]="NATURE/DIRTGROUND001" if floor else "TOOLS/TOOLSSKYBOX"; shell.append(h)
# ---------- write ----------
nid=[10]; used=collections.Counter()
def I(): nid[0]+=1; return nid[0]
g=lambda x:("%.4f"%x).rstrip("0").rstrip(".").replace("-0","0") if abs(x)<5e-5 else ("%.4f"%x).rstrip("0").rstrip(".")
def solid(b,vg,col):
    o=['\tsolid\n\t{\n\t\t"id" "%d"\n'%I()]
    for s in b["sides"]:
        n=s["n"]; ax=int(np.argmax(abs(n))); mat=b.get("mat") or s["mat"] or "TOOLS/TOOLSNODRAW"; used[mat]+=1
        U,V=(("[0 1 0 0]","[0 0 -1 0]"),("[1 0 0 0]","[0 0 -1 0]"),("[1 0 0 0]","[0 -1 0 0]"))[ax]
        lm=128 if s["area"]>4e6 else 64 if s["area"]>4e5 else 32 if s["area"]>6e4 else 16
        o.append('\t\tside\n\t\t{\n\t\t\t"id" "%d"\n\t\t\t"plane" "%s"\n\t\t\t"material" "%s"\n\t\t\t"uaxis" "%s 0.25"\n\t\t\t"vaxis" "%s 0.25"\n\t\t\t"rotation" "0"\n\t\t\t"lightmapscale" "%d"\n\t\t\t"smoothing_groups" "0"\n\t\t}\n'%(I()," ".join("(%s)"%" ".join(g(x) for x in p) for p in s["p"]),mat,U,V,lm))
    o.append('\t\teditor\n\t\t{\n\t\t\t"color" "%s"\n\t\t\t"visgroupid" "%d"\n\t\t\t"visgroupshown" "1"\n\t\t\t"visgroupautoshown" "1"\n\t\t}\n\t}\n'%(col,vg)); return "".join(o)
def ent(vg,kv,body=""): return 'entity\n{\n\t"id" "%d"\n%s%s\teditor\n\t{\n\t\t"color" "220 30 220"\n\t\t"visgroupid" "%d"\n\t\t"visgroupshown" "1"\n\t\t"visgroupautoshown" "1"\n\t}\n}\n'%(I(),"".join('\t"%s" "%s"\n'%x for x in kv.items()),body,vg)
VG=[(1,"Structure"),(2,"Detail geometry"),(3,"CS2 prop stand-ins"),(4,"Lights"),(5,"Spawns and markers"),(6,"Sky shell")]
out=['versioninfo\n{\n\t"editorversion" "400"\n\t"mapversion" "1"\n\t"formatversion" "100"\n\t"prefab" "0"\n}\nvisgroups\n{\n'+"".join('\tvisgroup\n\t{\n\t\t"name" "%s"\n\t\t"visgroupid" "%d"\n\t\t"color" "120 180 90"\n\t}\n'%(b,a) for a,b in VG)+'}\nworld\n{\n\t"id" "1"\n\t"mapversion" "1"\n\t"classname" "worldspawn"\n\t"skyname" "sky_tf2_04"\n\t"maxpropscreenwidth" "-1"\n']
out+=[solid(b,6,"90 90 200") for b in shell]+[solid(b,1,"0 180 220") for b in W]; out.append("}\n")
out+=[ent(2,{"classname":"func_detail"},solid(b,2,"0 200 100")) for b in D]+[ent(3,{"classname":"func_detail"},solid(b,3,"230 150 40")) for b in S]
vec=lambda p:" ".join(g(float(x)) for x in p); sites=0
for n in ents:
    k=cls(n); o=np.array(n["origin"]); y=round(n["angles"][1])%360
    if k in("info_player_counterterrorist","info_player_terrorist"):
        red=k.endswith("counterterrorist"); rep["RED spawns" if red else "BLU spawns"]+=1
        out.append(ent(5,{"classname":"info_player_teamspawn","origin":vec(o+[0,0,2]),"angles":"0 %d 0"%y,"TeamNum":"2" if red else "3","StartDisabled":"0"}))
    elif k=="light_rect":
        f=rot(n["angles"])[:,0]; rep["lights"]+=1
        out.append(ent(4,{"classname":"light","origin":vec(o+f*10),"_light":"255 244 225 90","_quadratic_attn":"1"}))
    elif k=="func_bomb_target":
        s="AB"[int(n["entity_properties"]["bomb_site_designation"])]; c=[mesh(m)[0] for m,_ in walk(n) if m.type=="CMapMesh"][0]; sites+=1
        out.append(ent(5,{"classname":"info_target","targetname":"bombsite_"+s,"origin":vec((c.min(0)+c.max(0))/2+[0,0,40])}))
out.append(ent(4,{"classname":"light_environment","origin":"970 -389 600","angles":"0 45 0","pitch":"-45","_light":"255 240 210 400","_ambient":"170 190 220 150","_lightHDR":"-1 -1 -1 1","_ambientHDR":"-1 -1 -1 1","SunSpreadAngle":"3"}))
out.append('cameras\n{\n\t"activecamera" "-1"\n}\n'); open(OUT,"w",newline="\r\n").write("".join(out))
json.dump({k:v for k,v in sorted(PL.items(),key=lambda t:-len(t[1]))},open(OUT[:-4]+"_props.json","w"),indent=0)
from srctools.vpk import VPK
have=set()
for p in("tf/tf2_misc_dir.vpk","hl2/hl2_misc_dir.vpk"): have|={f.filename.lower() for f in VPK(TF+p)}
print(dict(rep)); print("structural",len(W),"detail",len(D),"stand-ins",len(S)); print("\n".join(notes)); print(used.most_common()); print("MISSING MATERIALS",[m for m in used if "materials/%s.vmt"%m.lower() not in have])
