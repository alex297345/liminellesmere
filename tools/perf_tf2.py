"""python perf_tf2.py map.bsp [out.png]    what TF2 has to draw from spots all over a finished map: static props in view (visible areas, 90 degree view, fade distances), their draw calls and triangles.
   A frame's cost on a slow PC follows the DRAW CALLS (processor) first, triangles second. Compares builds; it is not a frame rate."""
import glob, math, os, struct, sys; import numpy as np; from srctools.bsp import BSP; from paths import *
def cost(mdl,cache={}):
    """[(switch distance metric, draw calls, triangles)] per LOD, and bounding radius"""
    if mdl not in cache:
        f=f"{TF_CUSTOM}/{mdl[:-4]}.dx90.vtx"
        if not os.path.exists(f): cache[mdl]=([(0,2,1500)],80.); return cache[mdl]
        d=open(f,"rb").read(); I=lambda o:struct.unpack_from("<i",d,o)[0]; L={}
        for b in range(I(28)):
            bo=I(32)+b*8
            for m in range(I(bo)):
                mo=bo+I(bo+4)+m*8
                for l in range(I(mo)):
                    lo=mo+I(mo+4)+l*12; q=L.setdefault(l,[struct.unpack_from("<f",d,lo+8)[0],0,0])
                    for k in range(I(lo)):
                        me=lo+I(lo+4)+k*9
                        for g in range(I(me)): so=me+I(me+4)+g*25; n=I(so+8); q[2]+=n//3; q[1]+=n>0
        h=open(f[:-9]+".mdl","rb").read(200); v=struct.unpack_from("<6f",h,104); cache[mdl]=([tuple(L[k]) for k in sorted(L)],math.dist(v[:3],v[3:])/2)
    return cache[mdl]
if __name__=="__main__":
    b=BSP(sys.argv[1]); P=b.props; pos=np.array([tuple(p.origin) for p in P]); C=[cost(p.model) for p in P]; sc=np.array([p.scaling if isinstance(p.scaling,float) else max(p.scaling) for p in P]); rad=np.array([c[1] for c in C])*sc
    dr=np.array([c[0][0][1] for c in C]); tr=np.array([c[0][0][2] for c in C]); LS=np.array([[c[0][min(k,len(c[0])-1)] for k in range(3)] for c in C]); LS[np.arange(len(C))[:,None],np.arange(3)[None,:]]*=1; LS[:,:,0][np.array([[k>=len(c[0]) for k in range(3)] for c in C])]=1e9; far=np.array([p.max_fade or 1e9 for p in P]); cl=[{l.cluster_id for l in p.visleafs} for p in P]
    import re; n=max(l.cluster_id for l in b.visleafs)+1; vis=np.zeros((n,len(P)),bool)
    for i,s in enumerate(cl):
        for c in s:
            if c>=0: vis[c,i]=1
    raw=b.lumps[[k for k in b.lumps if "VISIBILITY" in str(k)][0]].data; N=struct.unpack_from("<i",raw,0)[0]; pv=np.zeros((N,N),bool)
    for c in range(N):
        o=struct.unpack_from("<i",raw,4+c*8)[0]; k=0
        while k<(N+7)//8:
            if raw[o]: pv[c,k*8:k*8+8]=[raw[o]>>j&1 for j in range(8)][:max(0,N-k*8)]; k+=1; o+=1
            else: k+=raw[o+1]; o+=2
    print(f"{len(P)} props, {N} areas, seen from an average area: {pv.sum(1).mean()/N:.0%}")
    KEEP=[]; S=[]; seen={c:(pv[c]@vis[:N]) for c in range(N)} if N<6000 else {}
    for l in b.visleafs:
        if l.cluster_id<0 or l.cluster_id>=N: continue
        a,z=np.array(tuple(l.mins)),np.array(tuple(l.maxes)); m=(a+z)/2
        if (z-a)[:2].min()<48 or z[2]-a[2]<60 or a[2]>80 or a[2]<-40 or abs(m).max()>7000: continue
        e=np.array((m[0],m[1],a[2]+64)); v=pos-e; D=np.linalg.norm(v,axis=1); ok=seen[l.cluster_id]&(D<far); best=(0,0,0,0); lv=(D[:,None]/7.2>=LS[:,1:,0]).sum(1); d_=LS[np.arange(len(D)),lv,1]; t_=LS[np.arange(len(D)),lv,2]
        for yaw in range(0,360,45):
            t=math.radians(yaw); f=v[:,0]*math.cos(t)+v[:,1]*math.sin(t); s=np.abs(-v[:,0]*math.sin(t)+v[:,1]*math.cos(t)); w=ok&(f>-rad)&(s<f+rad*1.5); best=max(best,(int(d_[w].sum()),int(t_[w].sum()),int(w.sum()),yaw))
        S.append((*best,*e)); KEEP.append((best[0],l,ok,lv))
    S=np.array(S); print(f"{len(S)} spots. Draw calls looking the busiest way: middle spot {np.median(S[:,0]):.0f}, worst tenth {np.percentile(S[:,0],90):.0f}, worst {S[:,0].max():.0f} | triangles: {np.median(S[:,1])/1e3:.0f}k, {np.percentile(S[:,1],90)/1e3:.0f}k, {S[:,1].max()/1e3:.0f}k")
    for r in S[np.argsort(-S[:,0])][:1]: print("worst spot at",r[4:7].round(),"facing",r[3],"props",r[2])
    from collections import Counter; T=Counter(); U=Counter(); [(T.update({p.model:int(dr[i])}),U.update({p.model:int(tr[i])})) for i,p in enumerate(P)]
    print("draw calls by model:",[(k.split("/")[-1][:-4],v) for k,v in T.most_common(22)]); print("triangles by model:",[(k.split("/")[-1][:-4],v//1000) for k,v in U.most_common(22)]); print("all:",dr.sum(),"draws,",tr.sum()//1000,"k triangles; LODs on",sum(len(c[0])>1 for c in C),"props")
    k_=np.argsort(S[:,1])[len(S)//2]; _,l,ok,lv=KEEP[k_]; e=S[k_,4:7]; v=pos-e; yaw=math.radians(S[k_,3]); f=v[:,0]*math.cos(yaw)+v[:,1]*math.sin(yaw); s=np.abs(-v[:,0]*math.sin(yaw)+v[:,1]*math.cos(yaw)); w=ok&(f>-rad)&(s<f+rad*1.5); Q=Counter(); Z=Counter()
    for i in np.where(w)[0]: n_=re.sub(r"_\d+$|_x\d+$","",P[i].model.split("/")[-1][:-4]); Q[n_]+=int(LS[i,lv[i],2]); Z[n_]+=int(LS[i,lv[i],1])
    print("a middle spot, triangles:",Q.most_common(14)); print("   draw calls:",Z.most_common(10))
    if len(sys.argv)>2:
        from PIL import Image, ImageDraw; im=Image.new("RGB",(960,1320),(30,32,38)); g=ImageDraw.Draw(im); top=float(os.environ.get("TOP",S[:,0].max()))
        for r in S: q=min(1,r[0]/top); x,y=(5700-r[4])/10,(r[5]+7700)/10; g.rectangle((x-8,y-8,x+8,y+8),fill=(int(255*min(1,2*q)),int(255*min(1,2-2*q)),40))
        im.save(sys.argv[2])
