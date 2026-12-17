"""python lightplan.py map.bsp out.png    baked light of up-facing faces below z 60, from above (+x left, +y down, 8 units per pixel)"""
import sys,struct,numpy as np; from srctools.bsp import BSP, BSP_LUMPS as L; from PIL import Image
b=BSP(sys.argv[1]); g=lambda l:b.lumps[l].data; F,LD,PL,TI,SE,ED,VX=map(g,(L.FACES,L.LIGHTING,L.PLANES,L.TEXINFO,L.SURFEDGES,L.EDGES,L.VERTEXES)); X0,X1,Y0,Y1,U=-3700,5700,-7700,5300,8; W,H=int((X1-X0)/U),int((Y1-Y0)/U); I=np.zeros((H,W,3)); I[:]=(60,0,60); Z=np.full((H,W),-99.)
for i in range(len(F)//56):
    r=struct.unpack_from("<H2BiHhhh4Bif2i2iiHHI",F,i*56); ofs=r[12]
    if ofs<0 or r[8]==255: continue
    n=np.array(struct.unpack_from("<3f",PL,r[0]*20))*(-1 if r[1] else 1)
    if n[2]<.9: continue
    P=[]
    for k in range(r[4]):
        s=struct.unpack_from("<i",SE,(r[3]+k)*4)[0]; e=struct.unpack_from("<2H",ED,abs(s)*4); P.append(struct.unpack_from("<3f",VX,e[0 if s>=0 else 1]*12))
    P=np.array(P); z=P[:,2].max()
    if z>60 or z<-9: continue
    w,h=r[16]+1,r[17]+1; a=np.frombuffer(LD,np.uint8,w*h*4,ofs).reshape(h,w,4).astype(float); e=a[:,:,3].copy(); e[e>127]-=256; c=a[:,:,:3]*(2.0**e)[...,None]
    lm=np.array(struct.unpack_from("<8f",TI,r[5]*72+32)).reshape(2,4); x0,y0=P[:,0].min(),P[:,1].min(); x1,y1=P[:,0].max(),P[:,1].max()
    for py in range(max(0,int((y0-Y0)/U)),min(H,int((y1-Y0)/U)+1)):
        y=Y0+(py+.5)*U
        for px in range(max(0,int((X1-x1)/U)),min(W,int((X1-x0)/U)+1)):
            x=X1-(px+.5)*U; q=np.array((x,y,z,1.))
            if Z[py,px]>z: continue
            ins=True; m=len(P)
            for k in range(m):
                A,B=P[k],P[(k+1)%m]
                if ((B[0]-A[0])*(y-A[1])-(B[1]-A[1])*(x-A[0]))>1e-3: ins=False; break
            if not ins: continue
            u=int(np.clip(lm[0]@q-r[14],0,w-1)); v=int(np.clip(lm[1]@q-r[15],0,h-1)); I[py,px]=c[v,u]; Z[py,px]=z
Image.fromarray((255*np.clip(I/255,0,1)**.45).astype(np.uint8)).save(sys.argv[2]); print("ok")
