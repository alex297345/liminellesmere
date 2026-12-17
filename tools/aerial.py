"""Stitch the aerial close-ups onto the wide shot -> reference/aerial/mosaic.png, in pixels of the close-ups"""
import numpy as np, json; from PIL import Image; from scipy.signal import fftconvolve; from scipy.ndimage import gaussian_filter
D="../reference/aerial/"; L=lambda i:Image.open(D+f"{i}.webp").convert("RGB")
def bar(im):                                                        # scale bar: longest light run near the bottom edge
    a=np.asarray(im.convert("L")).astype(int)[-14:]; best=(0,0)
    for r in a:
        x=np.flatnonzero(r>150)
        if len(x): 
            for g in np.split(x,np.flatnonzero(np.diff(x)>2)+1): best=max(best,(len(g),int(g[0])))
    return best[0]-1
b=[bar(L(i)) for i in range(1,7)]; print("scale bars px",b); ppm=np.median(b[1:])/20; k=ppm/(b[0]/60); print("close-up px per metre",ppm,"zoom vs wide",round(k,4))
W=L(1).crop((0,0,999,926)); S=3; hp=lambda im:(lambda a:a-gaussian_filter(a,12))(np.asarray(im.convert("L"),float)); res={}
for i in range(2,7):
    c=L(i); c=c.crop((0,0,c.width,c.height-38)); best=None
    for q in np.linspace(k*.985,k*1.015,13):
        w=W.resize((round(999*q/S),round(926*q/S)),Image.LANCZOS); a=hp(w); t=hp(c.resize((c.width//S,c.height//S),Image.LANCZOS)); r=fftconvolve(a,t[::-1,::-1],"valid")/np.sqrt(np.maximum(fftconvolve(a**2,np.ones_like(t),"valid"),1)*(t**2).sum()); y,x=np.unravel_index(r.argmax(),r.shape)
        if best is None or r.max()>best[0]: best=(float(r.max()),float(q),int(x*S),int(y*S))
    res[i]=best; print(i,[round(v,3) for v in best])
q=float(np.mean([r[1] for r in res.values()])); M=W.resize((round(999*q),round(926*q)),Image.LANCZOS)
for i,(s,qq,x,y) in res.items():                                    # refine at full size
    c=L(i); c=c.crop((0,0,c.width,c.height-38)); x,y=round(x*q/qq),round(y*q/qq); t=hp(c.resize((c.width,c.height))); best=(-9,0,0); a0=hp(M)
    for dy in range(-9,10,1):
        for dx in range(-9,10,1):
            yy,xx=y+dy,x+dx
            if yy<0 or xx<0 or yy+t.shape[0]>a0.shape[0] or xx+t.shape[1]>a0.shape[1]: continue
            v=(a0[yy:yy+t.shape[0]:4,xx:xx+t.shape[1]:4]*t[::4,::4]).sum(); best=max(best,(v,xx,yy))
    res[i]=(best[1],best[2])
for i in(5,6,2,3,4): c=L(i); M.paste(c.crop((0,0,c.width,c.height-38)),res[i])
M.save(D+"mosaic.png"); json.dump(dict(ppm=q*b[0]/60,offsets=res),open(D+"mosaic.json","w")); print(M.size,"px/m",q*b[0]/60,res)
