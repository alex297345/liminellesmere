"""door textures: door_white is laid ONCE over a 56 x 112 door face (u = y/56 from the hinge, v = z/112 from the floor), so the grubby
handle area and the scuffed bottom land where people touch and kick a real school door; brushed_steel for the handles, hinges and kick plates"""
import json,os; import numpy as np; from PIL import Image
R=os.path.dirname(os.path.abspath(__file__))+"/../shared/textures/"; rng=np.random.default_rng(17)
def noise(b,h,w,sx=1,sy=1):
    f=np.fft.fft2(rng.normal(size=(h,w))); kx=np.fft.fftfreq(w)[None]*w*sx; ky=np.fft.fftfreq(h)[:,None]*h*sy; k=np.hypot(kx,ky); k[0,0]=1; a=np.real(np.fft.ifft2(f/k**b)); lo,hi=np.percentile(a,[1,99]); return np.clip((a-lo)/(hi-lo),0,1)
def save(name,c,hgt,r,s,**m):
    o=R+name; os.makedirs(o,exist_ok=True); g=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    dx=(np.roll(hgt,-1,1)-np.roll(hgt,1,1))*s; dy=(np.roll(hgt,-1,0)-np.roll(hgt,1,0))*s; n=np.dstack([-dx,dy,np.ones_like(hgt)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    g(c).save(o+"/color.png"); g(n/2+.5).save(o+"/normal.png"); g(r).save(o+"/rough.png"); json.dump(m,open(o+"/texture.json","w"),indent=1)
# ---- door_white: 512 wide x 1024 high ----
H,W=1024,512; y,x=np.mgrid[0:H,0:W]; u=x/W; v=1-y/H
base=np.array([233,232,225])/255; lo=noise(1.7,H,W); stip=noise(.25,H,W); roll=noise(1.2,H,W,sx=3,sy=.25)      # big soft unevenness, fine paint stipple, faint vertical roller marks
shade=.955+.035*lo+.012*(stip-.5)+.015*(roll-.5)
grime=np.zeros((H,W))
g2=lambda cu,cv,su,sv:np.exp(-((u-cu)/su)**2-((v-cv)/sv)**2)
grime+=.55*g2(.9,.46,.11,.09)+.25*g2(.93,.62,.06,.08)                                      # hands round the lever and on the push zone above it
for _ in range(60):                                                                       # finger marks near the handle and the free edge
    cu,cv=rng.normal(.88,.06),rng.normal(.5,.12); grime+=rng.uniform(.05,.18)*g2(cu,cv,rng.uniform(.008,.02),rng.uniform(.006,.016))
grime+=.5*np.clip(1-v/.11,0,1)**1.6*(.55+.9*noise(.9,H,W,sx=.4,sy=2))                     # shoe scuffs along the bottom
sc=np.zeros((H,W))
for _ in range(40):                                                                       # short dark scrapes low on the door
    cv=abs(rng.normal(0,.06)); cu=rng.uniform(.03,.97); L=rng.uniform(.02,.12); a=rng.normal(0,.12)
    d=np.abs((v-cv)-a*(u-cu)); m=(np.abs(u-cu)<L/2)&(d<rng.uniform(.0008,.002)); sc[m]+=rng.uniform(.08,.3)
for _ in range(7):                                                                       # chips in the paint, a few anywhere
    cu,cv=rng.uniform(.03,.97),rng.uniform(.02,.98); r=rng.uniform(.0015,.004); sc[np.hypot((u-cu)*.5,v-cv)<r]+=.22
edge=np.clip(1-np.minimum.reduce([u,1-u])/.03,0,1)**2*.25+np.clip(1-v/.02,0,1)*.2           # edges a touch darker where the paint is handled
dirt=np.array([150,140,122])/255
c=base[None,None]*shade[...,None]
k=np.clip(.42*grime+edge,0,.6)[...,None]; c=c*(1-k)+dirt[None,None]*k
c=c*(1-.55*np.clip(sc,0,1)[...,None])
save("door_white",c,.03*stip+.02*roll-.05*np.clip(sc,0,1),np.clip(.32+.1*lo+.25*grime+.2*np.clip(sc,0,1),0,1),2.5,tf2_surfaceprop="Wood",cs2_surfaceprop="wood")
# ---- brushed_steel: tiling, streaks along u. Not a true metal (metal=0, like galvanised): with nothing to reflect, full metal renders black in CS2 ----
N=512; br=noise(.9,N,N,sx=3,sy=.02); fine=noise(.3,N,N)
c=np.array([176,178,178])/255*(.84+.18*br+.06*fine)[...,None]
save("brushed_steel",c,.15*br,np.clip(.3+.12*br,0,1),3,metal=0,tf2_surfaceprop="Metal",cs2_surfaceprop="metal")
print("made door_white brushed_steel")
