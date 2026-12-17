"""Can a TF2 player get around? Reads a finished .bsp's own packed collision files plus the .vmf's brushes, floods outwards from the spawns.
   python walk_tf2.py ../maps/koth_school_aNN picture   -> picture.png: green reachable, red blocked by props, blue floor that brushes cut off"""
import sys,os,re,struct,zipfile,io,collections,numpy as np, walk, phy
from srctools.bsp import BSP; from paths import TF_CUSTOM
def rotm(a):
    p,y,r=np.radians(a); cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
    return np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]])
def load(base):
    from scipy.spatial import ConvexHull
    vmf,B=walk.brushes(base+".vmf"); pak=BSP(base+".bsp").pakfile if os.path.exists(base+".bsp") else None; names={n.lower():n for n in pak.namelist()} if pak else {}; C={}; P=[]; stock=collections.Counter()
    for e in vmf.entities:
        if e["classname"]!="prop_static" or e["solid"]!="6": continue
        m=e["model"].lower(); k=m[:-4]+".phy"
        if k not in C:
            C[k]=None
            if not pak and os.path.exists(f"{TF_CUSTOM}/{k}"): C[k]=phy.phy(f"{TF_CUSTOM}/{k}")       # not compiled yet: take the files on disk
            elif k in names: open("_t.phy","wb").write(pak.read(names[k])); C[k]=phy.phy("_t.phy"); os.remove("_t.phy")
        if C[k] is None: stock[m]+=1; continue
        R=rotm([float(x) for x in e["angles"].split()]); o=np.array([float(x) for x in e["origin"].split()])
        for v in C[k]:
            w=v@R.T+o
            try: h=ConvexHull(w)
            except Exception: continue
            q=np.unique(h.equations.round(5),axis=0); P.append((q[:,:3],-q[:,3],w.min(0),w.max(0),m))
    return vmf,B,P,stock
XY,Z=4,8; HW,TALL=24.6,74          # TF2's player is 49 wide and 82 tall (8 less here, because heights are tested in steps of 8)
class Fine:
    """exact player box at every 4 units: is there room with the feet here?"""
    def __init__(g,B,lo,hi,base=None):
        g.lo=np.array(lo,float); g.n=((np.array(hi)-g.lo)/[XY,XY,Z]).astype(int); g.O=base.O.copy() if base else np.zeros(g.n,bool); c=np.array([XY,XY,Z]); e=np.array([HW,HW,TALL/2]); up=np.array([0,0,TALL/2])
        for N,D,a,b,_ in B:
            A,C=a-e-up,b+e-up; i0=np.maximum(np.ceil((A-g.lo)/c).astype(int),0); i1=np.minimum(np.ceil((C-g.lo)/c).astype(int),g.n)
            if (i1<=i0).any(): continue
            ax=[g.lo[k]+np.arange(i0[k],i1[k])*c[k] for k in range(3)]; ok=np.ones(i1-i0,bool)
            for k in range(3): s=[None]*3; s[k]=slice(None); ok&=((ax[k]>A[k]+.01)&(ax[k]<C[k]-.01))[tuple(s)]
            for n,d in zip(N,D):
                if abs(n).max()<.9999: ok&=(n[0]*ax[0][:,None,None]+n[1]*ax[1][None,:,None]+n[2]*(ax[2]+TALL/2)[None,None,:])<d+abs(n)@e-.01
            g.O[tuple(slice(i0[k],i1[k]) for k in range(3))]|=ok
    def graph(g):
        """standing places and the steps between them: (graph, places, index of each place, floor table)"""
        from scipy.sparse import csr_matrix
        O=g.O; nz=g.n[2]; land=np.full(g.n,-1,np.int8); land[:,:,0]=np.where(O[:,:,0],-1,0)
        for z in range(1,nz): land[:,:,z]=np.where(O[:,:,z],-1,np.where(O[:,:,z-1],z,land[:,:,z-1]))
        zz=np.arange(nz,dtype=np.int8); stand=land==zz; I=np.full(g.n,-1,np.int32); X=np.argwhere(stand); I[stand]=np.arange(len(X)); src,dst=[],[]
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            x,y=X[:,0]+dx,X[:,1]+dy; ok=(x>=0)&(y>=0)&(x<g.n[0])&(y<g.n[1]); ix=np.flatnonzero(ok); x,y,k=x[ok],y[ok],X[ok,2]; t=np.full(len(ix),-1)
            for s in(0,1,2):                                        # level, or a step up of 18
                zc=np.minimum(k+s,nz-1); free=~O[x,y,zc]; here=~O[X[ix,0],X[ix,1],zc]; m=(t<0)&free&here; t[m]=land[x[m],y[m],zc[m]]
            m=t>=0; src.append(ix[m]); dst.append(I[x[m],y[m],t[m]])
        src,dst=np.concatenate(src),np.concatenate(dst); G=csr_matrix((np.ones(len(src),np.int8),(src,dst)),shape=(len(X),len(X))); return G,X,I,land
    def flood(g,starts):
        from scipy.sparse.csgraph import breadth_first_order
        G,X,I,land=g.graph(); nz=g.n[2]; R=np.zeros(g.n,bool); st=[]; bad=[]
        for p in starts:
            i,j,k=((np.array(p)-g.lo)/[XY,XY,Z]).round().astype(int); q=next((land[i,j,z] for z in range(k,min(k+4,nz)) if land[i,j,z]>=0),-1)
            if q<0: bad.append(p)
            else: st.append(I[i,j,q])
        seen=np.zeros(len(X),bool)
        for a in st:
            if not seen[a]: seen[breadth_first_order(G,a,return_predecessors=False)]=True
        R[tuple(X[seen].T)]=True; return R,bad
if __name__=="__main__":
    base=sys.argv[1]; vmf,B,P,stock=load(base); lo,hi=(-5600,-7700,-16),(5700,3000,240)
    sp=[[float(x) for x in e["origin"].split()] for e in vmf.entities if e["classname"]=="info_player_teamspawn"]; cp=[[float(x) for x in e["origin"].split()] for e in vmf.entities if e["classname"]=="team_control_point"]
    DOOR=("/door_leaf_","/door_single","_frame.mdl")                         # doors are shut on purpose in TF2 (rooms blocked off): they count as walls for the comparison
    Pd=[p for p in P if any(k in p[4] for k in DOOR)]; Po=[p for p in P if not any(k in p[4] for k in DOOR)]
    G0=Fine(B,lo,hi); G0=Fine(Pd,lo,hi,G0); R0,b0=G0.flood(sp); G=Fine(Po,lo,hi,G0); R,b=G.flood(sp); low=G.n[2]
    r,r0=R.any(2),R0.any(2); print(os.path.basename(base),"| reachable floor: %.1f%% of what it would be with no solid props apart from doors | spawns stuck: %d of %d"%(100*(r&r0).sum()/r0.sum(),len(b),len(sp)),b)
    for p in cp: i,j=((np.array(p)-G.lo)[:2]/XY).astype(int); print("control point reachable:",bool(r[i-20:i+21,j-20:j+21].any()))
    it=[(e["classname"],[float(x) for x in e["origin"].split()]) for e in vmf.entities if e["classname"].startswith("item_")]; lost=[]
    for n,p in it:
        i,j=((np.array(p)-G.lo)[:2]/XY).astype(int)
        if not r[max(i-8,0):i+9,max(j-8,0):j+9].any(): lost.append((n,p))
    print("pickups:",len(it),"out of reach:",lost); b=b+lost
    np.savez_compressed(sys.argv[2]+".npz",R=R,R0=R0,free=(~G.O[:,:,1:]&G.O[:,:,:-1]))
    from PIL import Image
    im=np.full((*r.shape,3),40,np.uint8); im[(~G0.O[:,:,2:14]&G0.O[:,:,1:13]).any(2)]=(70,90,190); im[r0]=(200,60,50); im[r]=(90,190,110); Image.fromarray(im[::-1].transpose(1,0,2)).save(sys.argv[2]+".png")
    if b or 100*(r&r0).sum()/r0.sum()<85: print("*** PLAYERS ARE BLOCKED: do not ship this map, look at",sys.argv[2]+".png"); sys.exit(1)
