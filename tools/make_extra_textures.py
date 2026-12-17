"""small later additions to shared/textures (make_school_textures.py holds the first set)"""
import json,os; import numpy as np; from PIL import Image
R=os.path.dirname(os.path.abspath(__file__))+"/../shared/textures/"; N=1024; rng=np.random.default_rng(3)
def noise(b):
    f=np.fft.fft2(rng.normal(size=(N,N))); k=np.hypot(np.fft.fftfreq(N)[None]*N,np.fft.fftfreq(N)[:,None]*N); k[0,0]=1; a=np.real(np.fft.ifft2(f/k**b)); lo,hi=np.percentile(a,[1,99]); return np.clip((a-lo)/(hi-lo),0,1)
c=np.array([148,153,150])/255*(.86+.1*noise(1.5)+.1*noise(.2))[...,None]; y,x=np.mgrid[0:N,0:N]; seam=((x%512)<3)|((y%1024)<3); c[seam]*=.8
o=R+"lino_grey"; os.makedirs(o,exist_ok=True); g=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); g(c).save(o+"/color.png"); Image.new("RGB",(64,64),(128,128,255)).save(o+"/normal.png"); Image.new("L",(64,64),120).save(o+"/rough.png"); json.dump(dict(tf2_surfaceprop="Tile",cs2_surfaceprop="tile"),open(o+"/texture.json","w"),indent=1)

c=np.array([214,96,138])/255*(.78+.4*noise(1.1))[...,None]; o=R+"flower_pink"; os.makedirs(o,exist_ok=True); g(c).save(o+"/color.png"); Image.new("RGB",(64,64),(128,128,255)).save(o+"/normal.png"); Image.new("L",(64,64),170).save(o+"/rough.png"); json.dump(dict(tf2_surfaceprop="Grass",cs2_surfaceprop="grass"),open(o+"/texture.json","w"),indent=1)
