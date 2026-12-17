"""python tf2_fast.py <vmf without .vmf>     makes a finished TF2 map cheap to draw (build.py runs it last, on both game modes; measure with perf_tf2.py)
   1. neighbouring props are merged into one model per area (studiomdl), collision pieces kept one by one
   2. furniture and lamps fade out far away     3. trees and plants get two simpler shapes for a distance
   Why: players with slower processors had 30 fps. The whole school counts as visible from everywhere (windows, open doors), so TF2 drew all 4,311 props, about 7,000 draw calls."""
import collections, glob, json, os, random, re, shutil, subprocess, sys; from concurrent.futures import ThreadPoolExecutor
import numpy as np, phy; from walk_tf2 import rotm; from paths import *
base=sys.argv[1]; tag=os.path.basename(base); T=open(base+".vmf").read(); DST=f"{TF_CUSTOM}/models/shared"; SRC=f"{TF}/tf/models/shared"; HEAD='version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\ntriangles\n'
PLANT=re.compile(r"(tree|shrub|hedge|bush|plant|groundcover)_"); ALONE=re.compile(r"map_|shade_sail|umbrella|flag|sign_|c_")        # those stay as they are
FURN=re.compile(r"^(chair|table|desk|stool|computer|book|cabinet|cupboard|bench_(science|metal|wood|changing)|light_|box_|bin_small|clock|curtain|keyboard|piano|kitchen|fridge|machine|cushion|couch|armchair|sink|basin|toilet|fume|dartboard|amp_|music|bed|locker|drum_)")       # from the start of the name: "bed" is also in "open_bay_ribbed", a wall
LODS=((500,.32,1.55),(1200,.10,2.5))          # from this distance (at 1080p; sooner on smaller screens): share of the leaves kept, and how much bigger they get
SW=lambda d:round(d/7.2)                    # the engine counts in 100 / (pixels per unit)
def studio(qc,n):
    r=subprocess.run([STUDIOMDL,"-nop4","-game",f"{TF}/tf",qc.replace("/","\\")],capture_output=True,text=True,errors="replace",cwd=os.path.dirname(STUDIOMDL)); got=glob.glob(f"{SRC}/{n}.*")
    for f in got: shutil.move(f,f"{DST}/{os.path.basename(f)}")
    return all(any(f.endswith(e) for f in got) for e in(".mdl",".vvd",".dx90.vtx")),r.stdout+r.stderr
def source(m):
    """model name -> (folder of the unscaled original, scale)"""
    if os.path.exists(f"{BUILD}/{m}/{m}.smd"): return m,1.
    b=re.sub(r"_x\d{3}$","",m); return b,float(re.search(r"\$scale ([\d.]+)",open(f"{BUILD}/{b}/{m}.qc").read())[1])
def tris(p):
    L=open(p).read().split("triangles\n",1)[1].split("\n"); M=[]; V=[]
    for i in range(0,len(L)-3,4):
        if L[i].strip()=="end": break
        M.append(L[i].strip()); V.append([[float(x) for x in l.split()[1:9]] for l in L[i+1:i+4]])
    return M,np.array(V)
def write(p,M,V):
    open(p,"w",newline="\n").write(HEAD+"".join(m+"\n"+"".join("0 %.4f %.4f %.4f %.5f %.5f %.5f %.5f %.5f\n"%tuple(v) for v in t) for m,t in zip(M,V))+"end\n")
def pieces(V):
    """triangles joined by shared corners: one number per triangle"""
    ids={}; par=[]
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    R=[]
    for t in V:
        q=[]
        for v in t:
            k=tuple(np.round(v[:3],2))
            if k not in ids: ids[k]=len(par); par.append(len(par))
            q.append(f(ids[k]))
        par[f(q[1])]=f(q[0]); par[f(q[2])]=f(q[0]); R.append(q[0])
    return np.array([f(r) for r in R])
# ---- 3. simpler plants ----
def lods(b):
    M,V=tris(f"{BUILD}/{b}/{b}.smd"); P=pieces(V); G=collections.defaultdict(list); [G[p].append(i) for i,p in enumerate(P)]; wood=lambda m:m.startswith(("timber","bark")) and not b.startswith("plant_"); L=[g for g in G.values() if not wood(M[g[0]])]
    if len(L)<12: return False
    keep=[i for g in G.values() if wood(M[g[0]]) for i in g]; random.Random(b).shuffle(L)
    for k,(_,share,big) in enumerate(LODS,1):
        m=[M[i] for i in keep]; v=[V[i] for i in keep]
        for g in L[:max(8,int(len(L)*share))]:
            q=V[g].copy(); c=q[:,:,:3].reshape(-1,3).mean(0)
            if b.startswith("plant_"): c[2]=q[:,:,2].min()             # blades stay on the ground
            f=np.array([big,big,1. if b.startswith("plant_") else big]); q[:,:,:3]=c+(q[:,:,:3]-c)*f; m+=[M[i] for i in g]; v+=list(q)
        write(f"{BUILD}/{b}/{b}_lod{k}.smd",m,v)
    return True
def plant(m):
    b,_=source(m); qc=f"{BUILD}/{b}/{m}.qc"; t=open(qc).read(); mdl=f"{DST}/{m}.mdl"
    if f"$lod {SW(LODS[0][0])} " in t and os.path.getmtime(mdl)>=os.path.getmtime(qc): return None
    t=t.split("$lod ")[0]+"".join(f'$lod {SW(d)} {{\n\treplacemodel "{b}.smd" "{b}_lod{k}.smd"\n}}\n' for k,(d,_,_) in enumerate(LODS,1)); open(qc,"w",newline="\n").write(t); ok,l=studio(qc,m); return None if ok else f"{m}: {l[-300:]}"
# ---- the map's props ----
E=[]
for x in re.finditer(r'entity\n\{\n.*?\n\}\n',T,re.S):
    if '"classname" "prop_static"' in x[0]:
        k=dict(re.findall(r'^\t"([^"]+)" "([^"]*)"',x[0],re.M)); m=k["model"]
        if m.startswith("models/shared/"): E.append((x.span(),k,m[14:-4]))
names={m for _,_,m in E if PLANT.match(m)}; bases={source(m)[0] for m in names}; good={b for b in bases if lods(b)}
with ThreadPoolExecutor(8) as ex: bad=[r for r in ex.map(plant,[m for m in sorted(names) if source(m)[0] in good]) if r]
if bad: sys.exit("PLANT MODELS FAILED\n"+"\n".join(bad))
# ---- 1. merge ----
REN={}
def finer(M,V,T=80.):
    """TF2 lights models at their corners only: big faces get corners inside them"""
    m,v=[],[]
    for a,t in zip(M,V):
        e=max(np.linalg.norm(t[i,:3]-t[i-1,:3]) for i in range(3)); area=np.linalg.norm(np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]))/2; n=min(5,int(np.ceil(e/T))) if area>700 else 1
        if n<2: m.append(a); v.append(t); continue
        g=lambda i,j:t[0]*(1-(i+j)/n)+t[1]*i/n+t[2]*j/n
        for i in range(n):
            for j in range(n-i):
                m.append(a); v.append(np.array([g(i,j),g(i+1,j),g(i,j+1)]))
                if i+j<n-1: m.append(a); v.append(np.array([g(i+1,j),g(i+1,j+1),g(i,j+1)]))
    return m,np.array(v)
def mesh(m):
    if m not in REN:
        b,s=source(m); R=tris(f"{BUILD}/{b}/{b}.smd"); R=R if PLANT.match(m) else finer(*R); p=f"{BUILD}/{b}/{b}_phys.smd"; H=[]
        if os.path.exists(p) and os.path.exists(f"{DST}/{m}.phy"): v=tris(p)[1]; g=pieces(v); H=[v[g==k] for k in dict.fromkeys(g)]
        REN[m]=(R[0],R[1],H,s,json.load(open(f"{BUILD}/{b}/{b}.json")),(re.search(r'\$surfaceprop "([^"]+)"',open(f"{BUILD}/{b}/{b}.qc").read()) or [0,"Default"])[1])
    return REN[m]
MERGE_PLANTS=False         # tried 2026-12-17: merged plants switch to their simple shapes later, 1.0 against 0.65 million triangles in view, and no fewer draw calls
DISTANT=False              # simple far shapes for merged pieces: not tried since the black walls of 2026-12-17 were explained (bump maps, see build_textures.py); fast enough without
SC={}
def PLAIN(m,g=3.):
    """a prop without its rounded edges: corners pulled onto a 3-unit grid, triangles that vanish dropped; a part that would vanish whole (a thin bar) stays as it is"""
    b,_=source(m)
    if b not in SC:
        M,V,*_=mesh(b) if b==m else (*tris(f"{BUILD}/{b}/{b}.smd"),); P=pieces(V); W=V.copy(); W[:,:,:3]=np.round(V[:,:,:3]/g)*g; n=np.linalg.norm(np.cross(W[:,1,:3]-W[:,0,:3],W[:,2,:3]-W[:,0,:3]),axis=1); real=np.linalg.norm(np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]),axis=1); ok=n>.5; keep=np.zeros(len(V),bool); out=V.copy()
        for p_ in np.unique(P):
            i=P==p_
            if n[i][ok[i]].sum()>.6*real[i].sum(): keep|=i&ok; out[i]=W[i]
            else: keep|=i
        SC[b]=([M[i] for i in np.where(keep)[0]],out[keep]) if keep.sum()<.8*len(V) else (M,V)
    return SC[b]
LC={}
def LOW(m,z):
    b,_=source(m)
    if (b,z) not in LC: LC[b,z]=tris(f"{BUILD}/{b}/{b}_lod{z+1}.smd") if b in good else tris(f"{BUILD}/{b}/{b}.smd")
    return LC[b,z]
cells=collections.defaultdict(list)
for j,(sp,k,m) in enumerate(E):
    if ALONE.match(m) or PLANT.match(m) and not MERGE_PLANTS: continue
    pl=bool(PLANT.match(m)); o=np.array([float(x) for x in k["origin"].split()]); furn=not pl and bool(FURN.search(m)) and not m.startswith("court"); C=512 if furn else (768 if m.startswith("tree") else 512) if pl else 1024
    extra=tuple(sorted((a,b) for a,b in k.items() if a not in("id","origin","angles","model","fademindist","fademaxdist","fadescale","screenspacefade","classname")))
    cells[("plant"+str(C) if pl else furn,"light_" in m,tuple((o//[C,C,256]).astype(int)) if furn else tuple((o[:2]//C).astype(int)),extra)].append(j)
NV={}
def corners(m):
    """corner points of all its shapes together: TF2 allows 65,536 in a model, and studiomdl leaves half a model behind when there are more"""
    if m not in NV: NV[m]=sum(len(np.unique(np.round(v.reshape(-1,8),3),axis=0)) for v in([mesh(m)[1]]+([LOW(m,0)[1],LOW(m,1)[1]] if PLANT.match(m) else [])))
    return NV[m]
jobs=[]
for key,L in sorted(cells.items(),key=str):
    L.sort(key=lambda j:E[j][2]); cur=[]; t=h=0      # t: corner points, h: collision pieces
    for j in L:
        M,V,H,*_=mesh(E[j][2]); hh=len(H) if E[j][1].get("solid")=="6" else 0
        if cur and (t+corners(E[j][2])>(42000 if str(key[0])[:5]=="plant" else 30000) or h+hh>100): jobs.append((key,cur)); cur=[]; t=h=0
        cur.append(j); t+=corners(E[j][2]); h+=hh
    if cur: jobs.append((key,cur))
for f in glob.glob(f"{DST}/c_{tag}_*"): os.remove(f)
def merge(a):
    n_,(key,L)=a
    if len(L)<2: return None
    n=f"c_{tag}_{n_:03d}"; d=f"{BUILD}/{n}"; os.makedirs(d,exist_ok=True); c=np.round(np.mean([[float(x) for x in E[j][1]["origin"].split()] for j in L],0)); RM,RV,PV=[],[],[]; mats=set(); is_pl=str(key[0])[:5]=="plant"; LM=[[],[]]; LV=[[],[]]; SM,SV=[],[]; sur=collections.Counter(); want=0.; hulls=0
    for j in L:
        k=E[j][1]; M,V,H,s,i,sf=mesh(E[j][2]); A=rotm([float(x) for x in k["angles"].split()]); o=np.array([float(x) for x in k["origin"].split()])-c
        v=V.copy(); v[:,:,:3]=(v[:,:,:3]*s)@A.T+o; v[:,:,3:6]=v[:,:,3:6]@A.T; RM+=M; RV+=list(v); mats|=set(i["materials"]); sur[sf]+=1
        if not is_pl: m2,v2=PLAIN(E[j][2]); v2=v2.copy(); v2[:,:,:3]=(v2[:,:,:3]*s)@A.T+o; v2[:,:,3:6]=v2[:,:,3:6]@A.T; SM+=m2; SV+=list(v2)
        if is_pl:
            for z in(0,1):
                m2,v2=LOW(E[j][2],z); v2=v2.copy(); v2[:,:,:3]=(v2[:,:,:3]*s)@A.T+o; v2[:,:,3:6]=v2[:,:,3:6]@A.T; LM[z]+=m2; LV[z]+=list(v2)
        if k.get("solid")=="6":
            for q in H:
                q=q.copy(); P=(q[:,:,:3]*s)@A.T+o; lo,hi=P.reshape(-1,3).min(0),P.reshape(-1,3).max(0); mid=(lo+hi)/2; hulls+=1; e=hi-lo; r=1-np.minimum(.04+.01*(hulls%12),.2*e)/np.maximum(e,1)      # a hair smaller, each a little differently: touching pieces are not welded
                P=mid+(P-mid)*r; N=P-mid; q[:,:,:3]=P; q[:,:,3:6]=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6); PV+=list(q); want+=float(np.prod(np.maximum(e,.5)))
    write(f"{d}/{n}.smd",RM,RV); j0=min(L,key=lambda j:np.linalg.norm(np.array([float(x) for x in E[j][1]["origin"].split()])-c)); o=np.array([float(x) for x in E[j0][1]["origin"].split()])-c; top=mesh(E[j0][2])[4]["max"][2]
    q=f'$modelname "shared/{n}.mdl"\n$staticprop\n$scale 1\n$origin 0 0 0 -90\n$surfaceprop "{sur.most_common(1)[0][0]}"\n$cdmaterials "models/shared/"\n$illumposition {o[0]:.1f} {o[1]:.1f} {o[2]+min(top,90)/2:.1f}\n$body body "{n}.smd"\n$sequence idle "{n}.smd" fps 1\n'
    r_=max(np.linalg.norm(np.array([float(x) for x in E[j][1]["origin"].split()])-c) for j in L)
    if DISTANT and not is_pl and len(SM)<.8*len(RM): write(f"{d}/{n}_lod1.smd",SM,SV); q+=f'$lod {SW(700+r_)} {{\n\treplacemodel "{n}.smd" "{n}_lod1.smd"\n}}\n'
    if is_pl:
        r_=max(np.linalg.norm(np.array([float(x) for x in E[j][1]["origin"].split()])-c) for j in L)
        for z in(0,1): write(f"{d}/{n}_lod{z+1}.smd",LM[z],LV[z]); q+=f'$lod {SW(LODS[z][0]+r_)} {{\n\treplacemodel "{n}.smd" "{n}_lod{z+1}.smd"\n}}\n'
    if hulls: write(f"{d}/{n}_phys.smd",["phys"]*len(PV),PV); q+=f'$collisionmodel "{n}_phys.smd" {{\n\t$concave\n\t$maxconvexpieces 128\n\t$mass 100\n}}\n'
    open(f"{d}/{n}.qc","w",newline="\n").write(q); json.dump(dict(materials=sorted(mats)),open(f"{d}/{n}.json","w")); ok,l=studio(f"{d}/{n}.qc",n); why=None
    for f in glob.glob(f"{d}/*.smd"): os.remove(f)          # 400 MB a map otherwise
    if not ok: why="no model: "+l[-200:]
    elif hulls:
        if not os.path.exists(f"{DST}/{n}.phy"): why="no collision"
        else:
            A=phy.phy(f"{DST}/{n}.phy"); got=phy.box(A)
            if len(A)!=hulls or abs(got-want)>want*.1+500: why=f"collision {len(A)} of {hulls} pieces, volume {got:.0f} of {want:.0f}"
    if why:
        for f in glob.glob(f"{DST}/{n}.*"): os.remove(f)
        return (n,why,L,None)
    far="-1"
    furn=key[0] is True
    if furn: far=3000 if key[1] else 1800
    kv={k:v for k,v in E[L[0]][1].items() if k not in("id","origin","angles","model","solid","fademindist","fademaxdist")}; kv.update(origin=" ".join("%d"%x for x in c),angles="0 0 0",model=f"models/shared/{n}.mdl",solid="6" if hulls else "0",fademindist=str(far-250) if furn else "-1",fadescale="1")
    if furn: kv["fademaxdist"]=str(far)
    return (n,None,L,kv)
with ThreadPoolExecutor(8) as ex: R=[r for r in ex.map(merge,enumerate(jobs)) if r]
gone={j for n,why,L,kv in R if not why for j in L}; left=[f"{n}: {why}, {len(L)} props left single ({', '.join(sorted({E[j][2] for j in L})[:5])})" for n,why,L,kv in R if why]
# ---- write the map ----
ids=max(int(x) for x in re.findall(r'"id" "(\d+)"',T)); out=[]; p=0
for j,((a,z),k,m) in enumerate(E):
    out.append(T[p:a]); p=z
    if j in gone: continue
    s=T[a:z]
    if FURN.search(m) and not PLANT.match(m) and not m.startswith("court"): far=3000 if "light_" in m else 1800; s=re.sub(r'\t"fademindist" "[^"]*"\n',f'\t"fademindist" "{far-250}"\n\t"fademaxdist" "{far}"\n',s)        # 2. fade the ones left single too
    elif PLANT.match(m) and not m.startswith(("tree","hedge")): s=re.sub(r'\t"fademindist" "[^"]*"\n','\t"fademindist" "2900"\n\t"fademaxdist" "3200"\n',s)
    out.append(s)
out.append(T[p:])
for n,why,L,kv in R:
    if not why: ids+=1; out.append('entity\n{\n\t"id" "%d"\n'%ids+"".join(f'\t"{a}" "{b}"\n' for a,b in kv.items())+"}\n")
open(base+".vmf","w",newline="\n").write("".join(out)); print(f"faster drawing: {len(gone)} props merged into {sum(not r[1] for r in R)} models, {len(names)} plant models with distant shapes; props in the map {len(E)} -> {len(E)-len(gone)+sum(not r[1] for r in R)}"); print("\n".join("  "+x for x in left[:12]))
if len(left)>len(R)*.15: sys.exit("TOO MANY MERGES FAILED")
