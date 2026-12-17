"""Generates tileable starter textures (original, licence-free). Re-running overwrites them."""
import numpy as np, os, json; from PIL import Image
R="../shared/textures/"; rng=np.random.default_rng(7); N=1024
def noise(beta,sx=1,sy=1):                                  # tileable: built in frequency space
    f=np.fft.fft2(rng.normal(size=(N,N))); kx=np.fft.fftfreq(N)[None]*N*sx; ky=np.fft.fftfreq(N)[:,None]*N*sy
    k=np.sqrt(kx**2+ky**2); k[0,0]=1; a=np.real(np.fft.ifft2(f/k**beta)); a-=a.min(); return a/a.max()
def save(name,col,h,rough,strength,**meta):
    os.makedirs(R+name,exist_ok=True); g=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)      # OpenGL (Y+), as Blender uses
    g(col).save(R+name+"/color.png"); g(n/2+.5).save(R+name+"/normal.png"); g(rough).save(R+name+"/rough.png"); json.dump(meta,open(R+name+"/texture.json","w"),indent=1)
y=np.arange(N)[:,None]/N*np.ones((1,N)); x=y.T
def grain(): return noise(1.1,1.6,.12)
b=y*8%1; gr=grain(); lip=np.clip((b-.955)/.02,0,1); h=.75*b*.35+.1*gr; h=np.where(b>.955,h*(1-lip),h)
tone=rng.uniform(.95,1.02,8)[(y*8).astype(int)]; c=np.array([.80,.77,.70])*(tone*(.9+.13*gr)*(1-.55*lip)*(1-.18*np.clip((.05-b)/.05,0,1)))[...,None]
save("siding",c,h,.72+.15*gr,9,tf2_surfaceprop="Wood",cs2_surfaceprop="wood")
p=x*6; b=p%1; gap=np.clip((np.abs(b-.5)-.482)/.012,0,1); gr=noise(1.1,.12,1.6); tone=rng.uniform(.82,1.08,6)[p.astype(int)]
c=np.array([.46,.30,.17])*(tone*(.7+.5*gr)*(1-.75*gap))[...,None]; save("planks",c,.5*(1-gap)+.14*gr,.6+.25*gr,8,tf2_surfaceprop="Wood",cs2_surfaceprop="wood")
a=noise(.9); c=np.array([.12,.13,.14])*(.8+.45*a)[...,None]; save("dark_metal",c,.2*a,.42+.2*a,5,metal=0,tf2_surfaceprop="Metal",cs2_surfaceprop="metal")
