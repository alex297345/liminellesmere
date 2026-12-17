"""python lightcheck.py map.bsp ...   share of near-black lightmap samples on up-facing ground faces"""
import sys,struct,numpy as np; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools"); from srctools.bsp import BSP, BSP_LUMPS as L
for f in sys.argv[1:]:
    b=BSP(f); F=b.lumps[L.FACES].data; LD=b.lumps[L.LIGHTING].data; PL=b.lumps[L.PLANES].data; tot=[]; 
    for i in range(len(F)//56):
        r=struct.unpack_from("<H2BiHhhh4Bif2i2iiHHI",F,i*56); ofs=r[12]; w,h=r[16]+1,r[17]+1; n=struct.unpack_from("<3f",PL,r[0]*20); 
        if ofs<0 or r[8]==255: continue
        a=np.frombuffer(LD,np.uint8,w*h*4,ofs).reshape(-1,4).astype(float); e=a[:,3].copy(); e[e>127]-=256; v=a[:,:3].mean(1)*2.0**e; side=r[1]; up=n[2]*(1 if not side else -1)
        tot.append((up>.9,w*h,(v<3).sum(),v.sum()))
    t=np.array(tot,float)
    for nme,q in(("ground",t[t[:,0]==1]),("other",t[t[:,0]==0])): print(f.split("/")[-1],nme,"samples",int(q[:,1].sum()),"black %.1f%%"%(100*q[:,2].sum()/q[:,1].sum()),"mean %.1f"%(q[:,3].sum()/q[:,1].sum()))
