import sys; from vmapgeo import *
els=load(sys.argv[1]); world=next(e for e in els if e.type=="CMapWorld")
C=collections.Counter; ents=C(); kinds=C(); phys=C(); par=C(); mats=C(); allv=[]; hidden=C(); fc=C(); det=[]
for n,ps in walk(world):
    if "entity_properties" in n: ents[cls(n)]+=1
    hidden[(n.type,n["force_hidden"],n["editorOnly"])]+=1
    if n.type!="CMapMesh": continue
    owner=next((cls(q) or q.type for q in reversed(ps)),"world"); par[owner]+=1; phys[n["physicsType"]]+=1
    v,fs=mesh(n); allv.append((owner,v.min(0),v.max(0)))
    for c in components(fs):
        k,vol=classify(v,c); u=v[sorted({i for l,_ in c for i in l})]; kinds[(owner,k)]+=1; fc[k]+=len(c); det.append((k,len(c),np.round(u.min(0)),np.round(u.max(0)),n["nodeID"]))
        for l,m in c: mats[m]+=np.linalg.norm(normal(v,l))/4096
print("entities",ents.most_common()); print("hidden",hidden); print("owner",par); print("phys",phys); print("components",kinds.most_common()); print("faces",fc)
A=np.array([a[1] for a in allv]);B=np.array([a[2] for a in allv]); print("bounds",A.min(0),B.max(0)); print("pct",np.percentile(A,[2,10,50],axis=0).round(),np.percentile(B,[50,90,98],axis=0).round())
print("TOP MATS (area in 64x64 tiles)"); [print("  %8.0f %s"%(a,m)) for m,a in mats.most_common(45)]
for k in("concave","open"):
    print(k,"largest by face count"); [print("  ",d) for d in sorted([d for d in det if d[0]==k],key=lambda d:-d[1])[:12]]
for o,a,b in sorted(allv,key=lambda t:-np.prod(t[2]-t[1]+1))[:14]: print("big",o,a.round(),b.round())
for o,a,b in allv:
    if o!="world": print("owned",o,a.round(),b.round())
