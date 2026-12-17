import math, numpy as np, collections
from dmx9 import load
def rot(a):
    p,y,r=[math.radians(x) for x in a]; cp,sp,cy,sy,cr,sr=math.cos(p),math.sin(p),math.cos(y),math.sin(y),math.cos(r),math.sin(r)
    return np.array([[cp*cy, sr*sp*cy-cr*sy, cr*sp*cy+sr*sy],[cp*sy, sr*sp*sy+cr*cy, cr*sp*sy-sr*cy],[-sp, sr*cp, cr*cp]])
def walk(n, parents=()):
    for c in n.get("children") or []:
        if c is None: continue
        yield c, parents; yield from walk(c, parents+(c,))
def cls(n): return n["entity_properties"].get("classname","") if "entity_properties" in n else ""
def mesh(m):
    """-> world verts, faces [(vertex loop, material)], per-face uv scale ignored"""
    md=m["meshData"]; pos=next(s["data"] for s in md["vertexData"]["streams"] if s["semanticName"]=="position")
    v=np.array(pos,float)[md["vertexDataIndices"]] if len(pos) else np.zeros((0,3))
    v=(v*np.array(m["scales"]))@rot(m["angles"]).T+np.array(m["origin"])
    mi=next((s["data"] for s in md["faceData"]["streams"] if s["semanticName"]=="materialindex"),None)
    fs=[]
    for f,e0 in enumerate(md["faceEdgeIndices"]):
        loop=[];e=e0
        while True:
            loop.append(md["edgeVertexIndices"][e]); e=md["edgeNextIndices"][e]
            if e==e0 or len(loop)>5000: break
        mat=md["materials"][mi[md["faceDataIndices"][f]]] if mi and md["materials"] else (md["materials"] or [""])[0]
        fs.append((loop,mat))
    return v,fs
def components(fs):
    par={}
    def find(x):
        while par.setdefault(x,x)!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for l,_ in fs:
        for a in l[1:]: par[find(a)]=find(l[0])
    g=collections.defaultdict(list)
    for f in fs: g[find(f[0][0])].append(f)
    return list(g.values())
def normal(v,l):
    p=v[l]; return 0.5*np.cross(p,np.roll(p,-1,0)).sum(0)
def classify(v,fs,eps=.1):
    edges=collections.Counter((l[i],l[(i+1)%len(l)]) for l,_ in fs for i in range(len(l)))
    closed=all(edges[(b,a)]==n for (a,b),n in edges.items())
    vol=sum(np.dot(v[l[0]],np.cross(v[l[i]],v[l[i+1]]))for l,_ in fs for i in range(1,len(l)-1))/6
    if not closed: return "open",vol
    if abs(vol)<1: return "flat",vol
    s=1 if vol>0 else -1; used=v[sorted({i for l,_ in fs for i in l})]; nonplanar=False
    for l,_ in fs:
        n=normal(v,l)*s; a=np.linalg.norm(n)
        if a<1e-3: continue
        n/=a; d=(v[l]@n)
        if np.ptp(d)>.25: nonplanar=True
        if (used@n).max()>d.mean()+max(eps,.25): return "concave",vol
    return "convex",vol
