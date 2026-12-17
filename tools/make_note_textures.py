"""textures for the notes of 2026-12-17: flag_nz (New Zealand flag, laid once on the flag prop) and mirror (dance room wall mirrors)"""
import json,os,math; import numpy as np; from PIL import Image, ImageDraw, ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+"/../shared/textures/"
def put(n,im,rough,**m):
    o=R+n; os.makedirs(o,exist_ok=True); im.save(o+"/color.png"); Image.new("RGB",(64,64),(128,128,255)).save(o+"/normal.png"); Image.new("L",(64,64),rough).save(o+"/rough.png"); json.dump(m,open(o+"/texture.json","w"),indent=1)
W,H=1024,512; S=4; im=Image.new("RGB",(W*S,H*S),(1,33,105)); d=ImageDraw.Draw(im); cw,ch=W*S//2,H*S//2; red,wh=(200,16,46),(255,255,255)
for col,t in((wh,.10),(red,.035)):                         # Union Jack in the canton: diagonals, then the cross
    for a,b in(((0,0),(cw,ch)),((0,ch),(cw,0))): d.line([a,b],fill=col,width=int(ch*t*2))
d.rectangle([0,ch,cw*1,ch*1+ch],fill=(1,33,105)); d.rectangle([cw,0,W*S,ch],fill=(1,33,105))          # diagonals stay inside the canton
for col,t in((wh,.17),(red,.10)): d.rectangle([cw/2-ch*t,0,cw/2+ch*t,ch],fill=col); d.rectangle([0,ch/2-ch*t,cw,ch/2+ch*t],fill=col)
def star(cx,cy,r,col):
    P=[(cx+r*(1 if k%2==0 else .42)*math.sin(k*math.pi/5),cy-r*(1 if k%2==0 else .42)*math.cos(k*math.pi/5)) for k in range(10)]; d.polygon(P,fill=col)
for fx,fy,r in((.75,.19,.058),(.86,.42,.052),(.655,.46,.058),(.75,.79,.066)): star(fx*W*S,fy*H*S,r*H*S*1.28,wh); star(fx*W*S,fy*H*S,r*H*S,red)
im=im.resize((W,H),Image.LANCZOS); n=np.asarray(im,float)/255; rng=np.random.default_rng(4); cloth=1-.06*rng.random((H,W,1)); x=np.linspace(0,1,W)[None,:,None]; fold=.93+.07*np.sin(x*17+.6)*np.sin(x*5)
put("flag_nz",Image.fromarray((np.clip(n*cloth*fold,0,1)*255).astype(np.uint8)),200,tf2_surfaceprop="Default",cs2_surfaceprop="cloth")
N=512; y,x=np.mgrid[0:N,0:N]/N; g=.80+.10*(1-y)+.05*np.exp(-((x-y*.35-.3)/.08)**2)+.03*np.exp(-((x-y*.35-.62)/.04)**2); c=np.dstack([g*.86,g*.92,g*.95])
put("mirror",Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)),18,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
print("made flag_nz mirror")
# ---- sign_map: the board by the front planter (note 123). Plain navy at the user's request: no name, shield or plan ----
rg=np.random.default_rng(5); n_=np.asarray(Image.fromarray((rg.random((20,30))*255).astype(np.uint8)).resize((768,512),Image.BICUBIC),float)[...,None]/255
put("sign_map",Image.fromarray((np.array([27,35,66])*(.94+.1*n_)+.5).astype(np.uint8)),95,tf2_surfaceprop="Metal",cs2_surfaceprop="metal"); print("made sign_map")

# ---- mural_blue: the painted end wall in the alcove beside the red porch (note 121): sky blue running down into green, weathered ----
N=512; rg=np.random.default_rng(9); y,x=np.mgrid[0:N,0:N]/N; nz=np.asarray(Image.fromarray((rg.random((24,24))*255).astype(np.uint8)).resize((N,N),Image.BICUBIC),float)/255; t=np.clip((y+.16*(nz-.5)-.45)/.4,0,1)[...,None]
c=np.array([62,128,186])/255*(1-t)+np.array([58,122,96])/255*t; c=c*(.86+.2*nz[...,None])*(1-.05*rg.random((N,N,1))); put("mural_blue",Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)),150,tf2_surfaceprop="Wood",cs2_surfaceprop="wood"); print("made mural_blue")
