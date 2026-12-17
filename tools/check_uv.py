"""Independent check: texture coordinates in the .vmf vs the .vmap, at shared corners."""
import sys; from vmapgeo import *; from tfcontent import texsize; from srctools import VMF,Keyvalues; from scipy.spatial import cKDTree
els=load(sys.argv[1]); w=next(e for e in els if e.type=="CMapWorld"); P=[];N=[];T=[]
for m,_ in walk(w):
    if m.type!="CMapMesh": continue
    md=m["meshData"]; t=next(s["data"] for s in md["faceVertexData"]["streams"] if s["semanticName"]=="texcoord"); v,fs=mesh(m)
    for (l,_),e0 in zip(fs,md["faceEdgeIndices"]):
        n=normal(v,l); a=np.linalg.norm(n); e=e0
        if a<1: continue
        while True:
            P.append(v[md["edgeVertexIndices"][e]]); N.append(n/a); T.append(t[md["edgeVertexDataIndices"][e]]); e=md["edgeNextIndices"][e]
            if e==e0: break
P,N,T=map(np.array,(P,N,T)); tree=cKDTree(P); good=bad=0; ex=[]
with open(sys.argv[2]) as f: vmf=VMF.parse(Keyvalues.parse(f))
for s in list(vmf.brushes)+[s for e in vmf.entities for s in e.solids]:
    if 3 in s.visgroup_ids or 6 in s.visgroup_ids: continue
    for f in s.sides:
        z=texsize(f.mat)
        if f.mat.upper().startswith("TOOLS") or not z: continue
        a,b,c=(np.array([p.x,p.y,p.z]) for p in f.planes); n=np.cross(a-b,c-b); n/=np.linalg.norm(n)
        for p in(a,b,c):
            i=[j for j in tree.query_ball_point(p,.05) if N[j]@n>.999]
            if not i: continue
            uv=np.array([(p@np.array([x.x,x.y,x.z])/x.scale+x.offset)/q for x,q in((f.uaxis,z[0]),(f.vaxis,z[1]))]); d=min(np.abs((uv-T[j]+.5)%1-.5).max() for j in i)
            if d<.01: good+=1
            else: bad+=1; ex.append((round(float(d),3),f.mat,p.round().tolist()))
print("corners matching CS2 alignment:",good,"off by >1%:",bad,ex[:6])
import collections; print(" mismatch by material",collections.Counter(e[1] for e in ex).most_common(6),"| by size",collections.Counter(round(e[0],1) for e in ex))
