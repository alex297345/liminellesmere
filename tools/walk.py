"""Walkability of a VMF for a TF2 hull: voxelise solids, then Dijkstra. Import load_grid()/Grid."""
import numpy as np, heapq
from srctools import VMF, Keyvalues
XY,Z=8,8
def brushes(path):
    with open(path) as f: vmf=VMF.parse(Keyvalues.parse(f))
    B=[]
    SK={"trigger_capture_area","func_respawnroom","func_respawnroomvisualizer","func_regenerate","trigger_multiple","func_door"}
    for s in list(vmf.brushes)+[s for e in vmf.entities if e["classname"] not in SK for s in e.solids]:
        N,D,P=[],[],[]
        for f in s.sides:
            a,b,c=(np.array([p.x,p.y,p.z]) for p in f.planes); n=np.cross(a-b,c-b); n/=np.linalg.norm(n); N.append(n); D.append(n@b); P+=[a,b,c]
        lo,hi=s.get_bbox(); B.append((np.array(N),np.array(D),np.array([lo.x,lo.y,lo.z]),np.array([hi.x,hi.y,hi.z]),s))
    return vmf,B
class Grid:
    def __init__(g,B,lo,hi):
        g.lo=np.array(lo,float); g.n=((np.array(hi)-g.lo)/[XY,XY,Z]).astype(int); g.S=np.zeros(g.n,bool); c=np.array([XY,XY,Z])
        for N,D,a,b,_ in B:
            i0=np.maximum(np.floor((a-g.lo)/c).astype(int),0); i1=np.minimum(np.ceil((b-g.lo)/c).astype(int),g.n)
            if (i1<=i0).any(): continue
            ax=[g.lo[k]+(np.arange(i0[k],i1[k])+.5)*c[k] for k in range(3)]; ok=np.ones(i1-i0,bool)
            for n,d in zip(N,D):
                slack=(abs(n)*c/2).sum()-.6
                ok&=(n[0]*ax[0][:,None,None]+n[1]*ax[1][None,:,None]+n[2]*ax[2][None,None,:])<d+slack
            g.S[tuple(slice(i0[k],i1[k]) for k in range(3))]|=ok
        F=g.S.copy(); r=3                                             # hull half width 24
        for ax in(0,1):
            cs=np.cumsum(np.pad(F,[(r+1,r) if k==ax else (0,0) for k in range(3)]).astype(np.int32),axis=ax); m=g.n[ax]
            F=(np.take(cs,np.arange(2*r+1,2*r+1+m),ax)-np.take(cs,np.arange(0,m),ax))>0
        cs=np.cumsum(np.pad(F,[(0,0),(0,0),(1,10)]).astype(np.int32),axis=2); h=10; up=(cs[:,:,h:h+g.n[2]]-cs[:,:,:g.n[2]])>0    # blocked within ~80u above
        below=np.zeros_like(F); below[:,:,1:]=F[:,:,:-1]; below[:,:,0]=True
        g.stand=~up&below
    def cell(g,p): return tuple(((np.array(p)-g.lo)/[XY,XY,Z]).astype(int))
    def near(g,p):
        i,j,k=g.cell(p); s=np.argwhere(g.stand[max(i-6,0):i+7,max(j-6,0):j+7,max(k-4,0):k+6]); 
        if not len(s): return None
        s=s+[max(i-6,0),max(j-6,0),max(k-4,0)]; return tuple(s[np.argmin(((s-[i,j,k])**2).sum(1))])
    def dist(g,srcs):
        D=np.full(g.n,np.inf,np.float32); H=[]; nb=[(1,0,8),(-1,0,8),(0,1,8),(0,-1,8),(1,1,11.31),(1,-1,11.31),(-1,1,11.31),(-1,-1,11.31)]; st=g.stand
        for p in srcs:
            c=g.near(p)
            if c: D[c]=0; H.append((0.,c))
        cols={}
        while H:
            d,(i,j,k)=heapq.heappop(H)
            if d>D[i,j,k]: continue
            for a,b,w in nb:
                x,y=i+a,j+b
                if not(0<=x<g.n[0] and 0<=y<g.n[1]): continue
                z=cols.get((x,y))
                if z is None: z=cols[(x,y)]=np.flatnonzero(st[x,y])
                for q in z:
                    if q-k<=2 and k-q<=30 and (q>=k or not g.S[x,y,q:k].any()):   # step up 18, drop 240
                        if d+w<D[x,y,q]: D[x,y,q]=d+w; heapq.heappush(H,(d+w,(x,y,int(q))))
        return D
