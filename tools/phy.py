"""Read TF2 collision files. What do the compiled .phy files really contain? Compare convex pieces with the pieces in the _phys.smd (connected by position)."""
import struct
import numpy as np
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
            if l and not r:                                          # terminal: ledge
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
