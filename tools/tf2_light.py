"""Repairs the light baked into models. VRAD gives a corner that sits inside another piece (a wall panel's edge inside a post) pure black, which smears over the whole panel.
   heal(map.bsp, folder): such corners take the light of the nearest good corners facing the same way; real shadows (they still have sky light) stay. Returns the changed files; build.py packs them."""
import os, struct, sys; import numpy as np; from scipy.spatial import cKDTree; from srctools.bsp import BSP; from paths import TF_CUSTOM
def corners(m):
    """positions and normals of a model's corners, in the order of its light file"""
    g=lambda e:open(f"{TF_CUSTOM}/{m[:-4]}{e}","rb").read(); d,v,x=g(".mdl"),g(".vvd"),g(".dx90.vtx"); vs=struct.unpack_from("<i",v,56)[0]; I=lambda o:struct.unpack_from("<i",x,o)[0]; A=np.frombuffer(v,np.float32,(len(v)-vs)//4,vs); nb,bo=struct.unpack_from("<2i",d,232); out=[]
    if struct.unpack_from("<i",v,48)[0] or I(20)!=1: return None            # several shapes: corners are stored in another order
    for bp in range(nb):
        _,nm,_,mo=struct.unpack_from("<4i",d,bo+bp*16)
        for q in range(nm):
            M=bo+bp*16+mo+q*148; nme,meo=struct.unpack_from("<2i",d,M+72); vi,=struct.unpack_from("<i",d,M+84); xb=I(32)+bp*8; xm=xb+I(xb+4)+q*8; xl=xm+I(xm+4)
            for k in range(nme):
                off,=struct.unpack_from("<i",d,M+meo+k*116+12); me=xl+I(xl+4)+k*9
                for s in range(I(me)):
                    sg=me+I(me+4)+s*25; n,o=I(sg),I(sg+4); out.append(np.frombuffer(x,np.uint8,n*9,sg+o).reshape(n,9)[:,4:6].copy().view(np.uint16)[:,0].astype(int)+vi//48+off)
    i=np.concatenate(out); w=lambda o:np.stack([A[(i*48+o)//4+c] for c in range(3)],1); return w(16),w(28)
def heal(bsp,out):
    b=BSP(bsp); N=set(b.pakfile.namelist()); os.makedirs(out,exist_ok=True); C={}; done=[]; fixed=total=0
    for i,p in enumerate(b.props):
        fs=[f for f in(f"sp_{i}.vhv",f"sp_hdr_{i}.vhv") if f in N]
        if not fs or not os.path.exists(f"{TF_CUSTOM}/{p.model[:-4]}.vvd"): continue
        if p.model not in C: C[p.model]=corners(p.model)
        if C[p.model] is None: continue
        P,Q=C[p.model]
        for f in fs:
            d=bytearray(b.pakfile.read(f)); h=struct.unpack_from("<6i",d,0)
            if h[4]!=len(P): continue
            M=[struct.unpack_from("<3i",d,40+k*28) for k in range(h[5])]; c=np.vstack([np.frombuffer(d,np.uint8,n*4,o).reshape(-1,4) for _,n,o in M]).astype(float); L=c[:,:3].max(1); total+=len(L); new=c.copy(); ax=np.argmax(np.abs(Q),1)*2+(np.take_along_axis(Q,np.argmax(np.abs(Q),1)[:,None],1)[:,0]>0)
            for a in range(6):
                I_=np.where(ax==a)[0]; good=I_[L[I_]>15]                      # 15 of 255: open shade is 25 to 45, a corner inside something 0 to 10
                if len(good)<4: continue
                D,J=cKDTree(P[good]).query(P[I_],k=min(16,len(good))); V=np.where(D<240,L[good][J],np.nan)
                with np.errstate(all="ignore"): import warnings; warnings.simplefilter("ignore"); shade=np.nanpercentile(V,25,axis=1)
                bad=(L[I_]<=15)&(L[I_]<.6*shade)&(np.isfinite(V).sum(1)>3)
                if not bad.any(): continue
                g2=good
                if len(g2)<3: continue
                D,J=cKDTree(P[g2]).query(P[I_[bad]],k=min(6,len(g2))); w=1/(D+4)**2; new[I_[bad],:3]=(c[g2][J][:,:,:3]*w[:,:,None]).sum(1)/w.sum(1)[:,None]; fixed+=int(bad.sum())
            if (new!=c).any():
                z=0; n8=new.round().clip(0,255).astype(np.uint8)
                for _,n,o in M: d[o:o+n*4]=n8[z:z+n].tobytes(); z+=n
                open(f"{out}/{f}","wb").write(d); done.append(f)
    print(f"  baked light repaired: {fixed} of {total} corners in {len(done)} props"); return done
