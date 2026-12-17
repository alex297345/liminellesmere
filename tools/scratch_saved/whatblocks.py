"""for every room that only props close off: which model opens it when taken away.  python scratch_saved/whatblocks.py ../maps/koth_school_aNN"""
import sys,os; sys.path.insert(0,"."); import numpy as np, walk_tf2 as W
from scipy import ndimage as nd
vmf,B,P,st=W.load(sys.argv[1]); lo,hi=(-5600,-7700,-16),(5700,3000,240)
sp=[[float(x) for x in e["origin"].split()] for e in vmf.entities if e["classname"]=="info_player_teamspawn"]
G0=W.Fine(B,lo,hi); G=W.Fine(P,lo,hi,G0); r=G.flood(sp)[0]; r2=r.any(2); r0=G0.flood(sp)[0].any(2)
L,n=nd.label(r0&~r2&(~G.O[:,:,1:9]&G.O[:,:,:8]).any(2))
for i,s in enumerate(nd.find_objects(L)):
    m=L[s]==i+1; c=m.sum()
    if c<500: continue
    a=np.array([-5600+s[0].start*4,-7700+s[1].start*4,-16]); b=np.array([-5600+s[0].stop*4,-7700+s[1].stop*4,240]); l=np.maximum(a-[160,160,0],lo); h=np.minimum(b+[160,160,0],hi); near=lambda A:[p for p in A if (p[3]>l-40).all() and (p[2]<h+40).all()]
    Bn,Pn=near(B),near(P); g0=W.Fine(Bn,l,h); i0=((l-np.array(lo))/[4,4,8]).astype(int); sub=r[tuple(slice(i0[k],i0[k]+g0.n[k]) for k in range(3))]
    X=np.argwhere(sub); X=X[::max(1,len(X)//300)]; S=[l+x*[4,4,8] for x in X]; res=[]
    def opens(Q):
        f=W.Fine(Q,l,h,g0).flood(S)[0].any(2); o=((a-l)/[4,4,8]).astype(int); return (f[o[0]:o[0]+m.shape[0],o[1]:o[1]+m.shape[1]]&m).sum()>.3*c
    for nm in sorted({p[4] for p in Pn}):
        if opens([p for p in Pn if p[4]!=nm]): res.append(os.path.basename(nm)[:-4])
    print(c*16,f"x {a[0]}..{b[0]} y {a[1]}..{b[1]} opened by removing:",res or "no single model",flush=True)
