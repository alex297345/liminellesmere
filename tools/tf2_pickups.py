"""python tf2_pickups.py map.vmf     fills the finished TF2 map with health and ammo, after add_koth.py / add_cp.py and before compiling.
Walking distances decide: wherever the nearest pickup (or resupply locker) is too long a walk, one more pair goes into a nook near there. Close to the points they are nearer together and smaller, further out they are bigger.
Nothing inside a spawn room, beside a point or in a doorway. At the end both teams must have about as much on their side."""
import os, shutil, sys, numpy as np, walk_tf2 as W
from scipy.sparse.csgraph import dijkstra
F=sys.argv[1]; T=F[:-4]+"_src"; shutil.copy2(F,T+".vmf"); vmf,B,P,_=W.load(T); os.remove(T+".vmf"); f3=lambda s:np.array([float(x) for x in s.split()])
GAP=[(1500,1000,"small","medium"),(3000,1500,"small","medium"),(1e9,2100,"medium","medium")]         # walk to the nearest point, how far apart, health, ammo
lo,hi=(-5600,-7700,-16),(5700,3000,240); G=W.Fine(P,lo,hi,W.Fine(B,lo,hi)); GR,X,I,land=G.graph(); pos=X*[4,4,8]+np.array(lo)
def at(p,r=20):
    i,j,k=((np.array(p,float)-lo)/[4,4,8]).round().astype(int); c=[]
    for a in range(i-r,i+r+1):
        for b in range(j-r,j+r+1):
            for z in range(max(k-4,0),min(k+5,G.n[2])):
                if land[a,b,z]==z: c.append((np.hypot(a-i,b-j)+abs(z-k),I[a,b,z]))
    return int(min(c)[1]) if c else None
E=lambda c:[e for e in vmf.entities if e["classname"]==c]; sp={t:[at(f3(e["origin"])) for e in E("info_player_teamspawn") if e["TeamNum"]==str(t)] for t in(2,3)}
dist=lambda L,lim=np.inf:dijkstra(GR,indices=sorted({q for q in L if q is not None}),unweighted=True,min_only=True,limit=lim/4)*4
dt={t:dist(sp[t][::4]) for t in sp}; cps=[at(f3(e["origin"])) for e in E("team_control_point")]; dp=dist(cps); ok=np.isfinite(dt[2])&np.isfinite(dt[3])&np.isfinite(dp)
S=min(float(dt[2][sp[3]].min()),float(dt[3][sp[2]].min())); ok&=(dt[2]+dt[3]<(1.6 if len(cps)==1 else 1.4)*S)&(dp<(6000 if len(cps)==1 else 3600))&(pos[:,2]<42)          # far corners nobody passes, and tops of things, do not count
for e in E("func_respawnroom"):
    v=np.array([[q.x,q.y,q.z] for s in e.solids for q in s.get_bbox()]); ok&=~((pos[:,:2]>v.min(0)[:2]-8)&(pos[:,:2]<v.max(0)[:2]+8)).all(1)
old=[f3(e["origin"]) for e in vmf.entities if e["classname"].startswith("item_healthkit")]; have=[at(p+[24,0,0]) for p in old]; dk=dist(have+sp[2]+sp[3])
# nooks: level free floor big enough for the pair, with something to stand against close by
idx=np.flatnonzero(ok); x,y,z=X[idx].T; good=np.ones(len(idx),bool)
for a in range(-11,12,2):
    for b in range(-6,7,2): good&=land[np.clip(x+a,0,G.n[0]-1),np.clip(y+b,0,G.n[1]-1),z]==z
side=np.zeros(len(idx),int)
for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)): side+=G.O[np.clip(x+a*17,0,G.n[0]-1),np.clip(y+b*17,0,G.n[1]-1),np.minimum(z+1,G.n[2]-1)]
thru=G.O[np.clip(x+17,0,G.n[0]-1),y,z]&G.O[np.clip(x-17,0,G.n[0]-1),y,z]|G.O[x,np.clip(y+17,0,G.n[1]-1),z]&G.O[x,np.clip(y-17,0,G.n[1]-1),z]          # walls on both sides: a doorway or a narrow passage
W.HW,W.TALL=1.,16; GT=W.Fine(P,lo,hi,W.Fine(B,lo,hi)); tz=np.full(len(idx),True)                       # real floor under both pickups, not a rail, a bench or a hedge the player's box rests on
for a in(-8,-6,-4,0,4,6,8):
    for b in(-3,0,3):
        i,j=np.clip(x+a,0,G.n[0]-1),np.clip(y+b,0,G.n[1]-1); tz&=~GT.O[i,j,z]&(np.where(z>0,GT.O[i,j,np.maximum(z-1,0)],True)|np.where(z>1,GT.O[i,j,np.maximum(z-2,0)],True))
good&=tz; cand=idx[good&(side>=2)&~thru&(dp[idx]>420)]; gap=np.select([dp<g[0] for g in GAP],[g[1] for g in GAP],2200.); new=[]
L=next(iter(v for v in vmf.vis_tree if "pawn" in v.name),None)
def put(c,o):
    e=vmf.create_ent(c,origin="%g %g %g"%tuple(o),TeamNum="0",StartDisabled="0",AutoMaterialize="1",fademindist="-1",angles="0 0 0"); L and e.visgroup_ids.add(L.id)
print("places to stand",len(X),"| nooks",len(cand),"| pickups before",len(have),"| longest walk to one: %d"%dk[ok].max())
while len(new)<60:
    r=np.where(ok,dk/gap,0); w=int(r.argmax())
    if r[w]<=1: break
    dw=dist([w],gap[w]*.55); c=cand[np.isfinite(dw[cand])]; c=c[dk[c]>gap[c]*.55]
    if not len(c): ok&=~np.isfinite(dw); continue                          # nowhere fitting there (a ledge, a narrow passage)
    q=int(c[(dw[c]-.3*dk[c]).argmin()]); new.append(q); dk=np.minimum(dk,dist([q]))
for q in new:
    g=next(g for g in GAP if dp[q]<g[0]); p=pos[q]
    for c,s,dx in(("item_healthkit_",g[2],-24),("item_ammopack_",g[3],24)): put(c+s,p+[dx,0,4])
    print("pair",g[2],"+",g[3],p,"red %d blu %d point %d"%(dt[2][q],dt[3][q],dp[q]))
al=np.array(have+new); v=np.array([1 if dp[q]<3000 else 2 for q in al]); n=[int(v[dt[t][al]<dt[5-t][al]*.95].sum()) for t in(2,3)]
print("pickup pairs %d -> %d | worth nearer RED %d, BLU %d | longest walk now %d, half of the map within %d"%(len(have),len(al),*n,dk[ok].max(),np.median(dk[ok])))
assert min(n)>=.6*max(n),"one team has far more on its side"
with open(F,"w") as f: vmf.export(f,inc_version=False)
