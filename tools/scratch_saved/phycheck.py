"""What do the compiled .phy files really contain? Compare convex pieces with the pieces in the _phys.smd (connected by position)."""
import sys,os,re,struct,glob,json; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from paths import *
import numpy as np
D=f"{TF_CUSTOM}/models/shared"
def phy(p):
    """list of convex pieces: arrays of vertices in game units (model space)"""
    b=open(p,"rb").read(); hs,_,n,_=struct.unpack_from("<4i",b,0); o=hs; out=[]
    for _ in range(n):
        size=struct.unpack_from("<i",b,o)[0]; s=o+4; e=s+size
        assert b[s:s+4]==b"VPHY",b[s:s+4]
        c=s+28                                             # compact surface
        root=struct.unpack_from("<i",b,c+32)[0]
        def walk(q):
            r,l=struct.unpack_from("<2i",b,q)
            if l:                                          # terminal: ledge
                L=q+l; pt,_,fl,nt=struct.unpack_from("<iiIh",b,L); P=L+pt; ids=set()
                for t in range(nt):
                    for k in range(3): ids.add(struct.unpack_from("<I",b,L+16+t*16+4+k*4)[0]&0xffff)
                v=np.array([struct.unpack_from("<3f",b,P+16*i) for i in sorted(ids)])/0.0254; out.append(np.c_[v[:,0],v[:,2],-v[:,1]])
            if r: walk(q+28); walk(q+r)
        walk(c+root); o=e
    return out
def smd(p):
    """pieces of an smd by shared corner position"""
    t=open(p).read().split("triangles\n")[1].split("\n"); V={}; par=[]
    def f(i):
        while par[i]!=i: i=par[i]
        return i
    for i in range(0,len(t)-3,4):
        if t[i].strip()=="end" : break
        ids=[]
        for l in t[i+1:i+4]:
            k=tuple(round(float(x),2) for x in l.split()[1:4])
            if k not in V: V[k]=len(par); par.append(len(par))
            ids.append(V[k])
        a=f(ids[0]); par[f(ids[1])]=a; par[f(ids[2])]=a
    g={}
    for k,i in V.items(): g.setdefault(f(i),[]).append(k)
    return [np.array(x) for x in g.values()]
box=lambda L:sum(float(np.prod(np.maximum(np.ptp(v,0),.5))) for v in L)
if __name__=="__main__":
    R=[]
    for p in sorted(glob.glob(D+"/*.phy")):
        n=os.path.basename(p)[:-4]; s=f"{BUILD}/{n}/{n}_phys.smd"; s=s if os.path.exists(s) else f"{BUILD}/{re.sub('_x[0-9]+$','',n)}/{re.sub('_x[0-9]+$','',n)}_phys.smd"
        a=phy(p); b=smd(s) if os.path.exists(s) else []; R.append((n,len(a),len(b),box(a),box(b)))
    for n,a,b,va,vb in R:
        if not n.startswith("map_") or n.endswith(("0","5")): print(f"{n:32} phy {a:3} want {b:3}  vol {va:12.0f} want {vb:12.0f}  x{va/max(vb,1):.1f}")
    m=[r for r in R if r[0].startswith("map_the_school")]; print("baked:",len(m),"single lump:",sum(r[1]==1 and r[2]>1 for r in m)); m=[r for r in R if not r[0].startswith("map_")]; print("props:",len(m),"single lump:",sum(r[1]==1 and r[2]>1 for r in m),"fewer:",sum(r[1]<r[2] for r in m))
