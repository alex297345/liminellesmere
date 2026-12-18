"""Textures for the street side (Street View comparison of 2026-12-18): rough paddock grass, still water, bare dirt, fresh asphalt, dark corrugated iron,
weathered diagonal boards, and the cut-out picture that stands at each end of the road. Re-running overwrites them.   python make_street_textures.py"""
import numpy as np, os, json, math; from PIL import Image, ImageDraw, ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+"/../shared/textures/"; N=1024; rng=np.random.default_rng(20)
def noise(beta,n=N):
    f=np.fft.fft2(rng.normal(size=(n,n))); kx=np.fft.fftfreq(n)[None]*n; ky=np.fft.fftfreq(n)[:,None]*n; k=np.hypot(kx,ky); k[0,0]=1; a=np.real(np.fft.ifft2(f/k**beta)); lo,hi=np.percentile(a,[1,99]); return np.clip((a-lo)/(hi-lo),0,1)
def save(name,c,h,r,s,**m):
    os.makedirs(R+name,exist_ok=True); g=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    g(c).save(R+name+"/color.png"); g(n/2+.5).save(R+name+"/normal.png"); g(np.broadcast_to(r,h.shape)).save(R+name+"/rough.png"); json.dump(m,open(R+name+"/texture.json","w"),indent=1); print("made",name)
rgb=lambda *v:np.array(v)/255; mix=lambda a,b,t:a[None,None]*(1-t[...,None])+b[None,None]*t[...,None]
big,mid,fine=noise(1.9),noise(1.2),noise(.5)
# paddock: long winter grass, olive with straw and dark wet patches
c=mix(rgb(66,84,36),rgb(104,106,54),np.clip((mid-.5)*1.8,0,1)); c=c*(1-.55*np.clip((big-.62)*3,0,1)[...,None])+rgb(44,56,28)[None,None]*.55*np.clip((big-.62)*3,0,1)[...,None]; c*= (.8+.4*fine)[...,None]
save("grass_rough",c,.6*mid+.4*fine,.95,4,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
# standing water under a pale sky
save("water_still",mix(rgb(112,130,146),rgb(160,174,186),big)*(.96+.06*mid)[...,None],.05*big,.12,1,tf2_surfaceprop="Water",cs2_surfaceprop="water")
save("dirt",mix(rgb(82,74,62),rgb(112,102,88),mid)*(.75+.45*fine)[...,None],.7*fine+.3*mid,.93,5,tf2_surfaceprop="Dirt",cs2_surfaceprop="dirt")
save("asphalt_patch",(rgb(64,63,63)[None,None]*(.8+.3*fine+.12*mid)[...,None]),.3*fine,.86,3,tf2_surfaceprop="Concrete",cs2_surfaceprop="concrete")
wn=np.clip((noise(.9)-.42)*5,0,1); save("paint_worn",mix(rgb(84,82,79),rgb(214,214,206),wn)*(.92+.12*fine)[...,None],.2*wn,.8,2,tf2_surfaceprop="Concrete",cs2_surfaceprop="concrete")       # road paint with the seal showing through
y,x=np.mgrid[0:N,0:N]/N; w=np.sin(y*2*np.pi*16); save("corrugated_dark",rgb(84,88,92)[None,None]*(.78+.2*w+.1*mid)[...,None],.5+.5*w,.6,5,tf2_surfaceprop="Metal",cs2_surfaceprop="metal")
# the front fence as Street View shows it: the same boards, faded to terracotta
os.makedirs(R+"boards_weathered",exist_ok=True); b=np.asarray(Image.open(R+"boards_diagonal/color.png").convert("RGB"))/255; g=b.mean(2,keepdims=True); b=np.clip((b*.72+g*.28)*np.array([1.55,1.6,1.62])+.02,0,1)
Image.fromarray((b*255).astype(np.uint8)).save(R+"boards_weathered/color.png"); [Image.open(R+"boards_diagonal/"+f).save(R+"boards_weathered/"+f) for f in("normal.png","rough.png")]; json.dump(dict(tf2_surfaceprop="Wood",cs2_surfaceprop="wood"),open(R+"boards_weathered/texture.json","w"),indent=1); print("made boards_weathered")
# ---- the end of the road: a cut-out of the road running on between hedges, 1280 x 320 units (0.8 px a unit). Ground line 24 units up (the paddock is lower than the road), horizon 70 above the road ----
W,H=1024,256; S=4; im=Image.new("RGB",(W*S,H*S),(0,0,0)); al=Image.new("L",(W*S,H*S),0); d=ImageDraw.Draw(im); a=ImageDraw.Draw(al); u=lambda q:q*.8*S                     # units -> px
hz=H*S-u(94); vx=u(640+0); ya=lambda z:H*S-u(z+24)                                                                  # z above the road -> px row
def both(poly,col): d.polygon(poly,fill=col); a.polygon(poly,fill=255)
both([(0,H*S),(W*S,H*S),(W*S,hz),(0,hz)],(72,90,38))                                                              # verges
both([(0,H*S),(u(300),H*S),(vx-u(8),hz),(0,hz)],(84,96,46))                                                       # rough side
r0,r1=u(640-335),u(640+335); both([(r0,ya(0)),(r1,ya(0)),(vx+u(5),hz),(vx-u(5),hz)],(86,84,81))                   # road
both([(r0,H*S),(r1,H*S),(r1,ya(0)),(r0,ya(0))],(86,84,81))
for k in range(9): t0=1-.62**k; t1=1-.62**(k+.45); p=lambda t,dx:(vx+dx*(1-t),ya(0)+(hz-ya(0))*t); both([p(t0,-u(3)),p(t0,u(3)),p(t1,u(3)),p(t1,-u(3))],(214,214,206))      # centre dashes
rs=np.random.default_rng(7)
def trees(side,far,near,col,hmax):                                                                               # a hedge or row of trees shrinking towards the vanishing point
    for k in range(60):
        t=k/59; xx=vx+side*(u(far)+(u(near)-u(far))*t**1.6); hh=u(10)+(u(hmax)-u(10))*t**1.3*(.7+.5*rs.random()); rr=hh*(.34+.2*rs.random()); cc=tuple(int(q*(.78+.4*rs.random())) for q in col)
        both([(xx-rr,hz+u(2)),(xx+rr,hz+u(2)),(xx+rr,hz-hh*.5),(xx-rr,hz-hh*.5)],cc); d.ellipse([xx-rr,hz-hh,xx+rr,hz-hh*.3],fill=cc); a.ellipse([xx-rr,hz-hh,xx+rr,hz-hh*.3],fill=255)
trees(-1,14,640,(52,70,34),150); trees(1,14,640,(46,64,32),190); trees(-1,60,700,(70,88,44),90)
for k in range(5): t=.25+.17*k; xx=vx-(u(18)+(u(430)-u(18))*t**1.6); hh=u(20)+u(250)*t**1.3; both([(xx-u(1.2)*t-1,hz),(xx+u(1.2)*t+1,hz),(xx+u(1.2)*t+1,hz-hh),(xx-u(1.2)*t-1,hz-hh)],(96,90,82))   # power poles
im=im.filter(ImageFilter.GaussianBlur(S*.6)).resize((W,H),Image.LANCZOS); al=al.resize((W,H),Image.LANCZOS).point(lambda v:255 if v>127 else 0)
c=np.asarray(im)/255*(.9+.2*noise(.8)[:H])[...,None]; os.makedirs(R+"street_end",exist_ok=True); Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(R+"street_end/color.png"); al.save(R+"street_end/alpha.png")
Image.new("RGB",(W,H),(128,128,255)).save(R+"street_end/normal.png"); Image.new("L",(W,H),235).save(R+"street_end/rough.png"); json.dump(dict(alphatest=True,onesided=True,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"),open(R+"street_end/texture.json","w"),indent=1); print("made street_end")
