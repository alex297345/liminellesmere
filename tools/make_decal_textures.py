"""Dirt and wear that lies ON other surfaces (overlays) for the look trial, docs/photoreal_todo.md item 4: damp stains, oil spots, bitumen-sealed cracks, the dark line in a gutter,
tyre marks, fallen leaves. Each is a colour picture plus alpha.png (how much of it shows); texture.json says "overlay". Re-running overwrites them.   python make_decal_textures.py"""
import numpy as np, os, json, math; from PIL import Image, ImageDraw, ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+"/../shared/textures/"; rng=np.random.default_rng(21)
def noise(beta,h,w=None,tile_x=False):
    w=w or h; f=np.fft.fft2(rng.normal(size=(h,w))); kx=np.fft.fftfreq(w)[None]*w; ky=np.fft.fftfreq(h)[:,None]*h; k=np.hypot(kx,ky); k[0,0]=1; a=np.real(np.fft.ifft2(f/k**beta)); lo,hi=np.percentile(a,[1,99]); return np.clip((a-lo)/(hi-lo),0,1)
def save(name,col,al):
    os.makedirs(R+name,exist_ok=True); h,w=al.shape; c=np.broadcast_to(np.asarray(col,float),(h,w,3)) if np.ndim(col)==1 else col
    Image.fromarray((np.clip(c,0,255)).astype(np.uint8)).save(R+name+"/color.png"); Image.fromarray((np.clip(al,0,1)*255).astype(np.uint8)).save(R+name+"/alpha.png")
    Image.new("RGB",(w,h),(128,128,255)).save(R+name+"/normal.png"); Image.new("L",(w,h),225).save(R+name+"/rough.png"); json.dump(dict(overlay=True,tf2_surfaceprop="Concrete",cs2_surfaceprop="concrete"),open(R+name+"/texture.json","w"),indent=1); print("made",name)
def edge(h,w,m=.16):                                                                      # 1 in the middle, 0 at every edge
    y,x=np.mgrid[0:h,0:w]; return np.clip(np.minimum(np.minimum(x,w-1-x)/(w*m),np.minimum(y,h-1-y)/(h*m)),0,1)
N=512
for k in range(3):                                                                         # damp, dirty patches on a road
    n=.6*noise(2.2,N)+.4*noise(1.2,N); y,x=np.mgrid[0:N,0:N]/N-.5; r=np.hypot(x,y)*2; a=np.clip((n-.38-.42*r**2)*4,0,1)*edge(N,N)*(.75+.25*noise(.6,N)); save(f"decal_stain_{'abc'[k]}",(38,37,36),a*.5)
n=noise(2.0,N); y,x=np.mgrid[0:N,0:N]/N-.5; r=np.hypot(x,y)*2; a=np.clip((n-.3-.75*r**2)*5,0,1)*edge(N,N); a=np.clip(a+.6*np.clip((noise(1.,N)-.72)*8,0,1)*(r<.8),0,1); save("decal_oil",(18,18,20),a*.72)
# cracks that were sealed with a line of bitumen: wandering black bands
im=Image.new("L",(1024*2,256*2),0); d=ImageDraw.Draw(im); rs=np.random.default_rng(4)
for k in range(3):
    x,y=30,rs.uniform(120,390); p=[(x,y)]
    while x<2020: x+=rs.uniform(25,70); y=float(np.clip(y+rs.normal(0,16),60,450)); p.append((x,y))
    d.line(p,fill=255,width=int(rs.uniform(5,8)),joint="curve")
    for q in p[::7]:
        if rs.random()<.5: d.line([q,(q[0]+rs.uniform(-40,60),q[1]+rs.choice((-1,1))*rs.uniform(40,110))],fill=255,width=4)
a=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)).resize((1024,256),Image.LANCZOS))/255; save("decal_crack",(20,20,21),np.clip(a*1.5,0,1)*.62*edge(256,1024,.04))
# the gutter: darkest against the kerb (top edge of the picture), fading out; repeats along its length
n=noise(1.6,128,1024); y=np.mgrid[0:128,0:1024][0]/127; a=np.clip((1-y)**1.6*(.55+.9*n)-.08,0,1); a[-6:]=0; c=np.broadcast_to(np.array((46,44,40.)),(128,1024,3))*(.8+.4*noise(.8,128,1024))[...,None]; save("decal_gutter",c,a*.7)
# tyre marks: two faint curved streaks
im=Image.new("L",(512,1024),0); d=ImageDraw.Draw(im)
for off in(0,150): d.arc([120+off-900,-200,120+off+60,1500],-40,40,fill=255,width=34)
a=np.asarray(im.filter(ImageFilter.GaussianBlur(5)))/255*(.5+.5*noise(.7,1024,512))*edge(1024,512,.1); save("decal_tyre",(24,24,25),a*.26)
# fallen leaves: small brown, tan and yellow leaves, thick in the middle and thinning out
S=3; im=Image.new("RGB",(N*S,N*S),(96,78,46)); al=Image.new("L",(N*S,N*S),0); d=ImageDraw.Draw(im); da=ImageDraw.Draw(al); rs=np.random.default_rng(9)
for k in range(4200):
    r=abs(rs.normal(0,.23)); t=rs.uniform(0,2*math.pi); cx,cy=(.5+r*math.cos(t))*N*S,(.5+r*math.sin(t))*N*S; L,Wd=rs.uniform(2.6,4.6)*S,rs.uniform(1.3,2.3)*S; an=rs.uniform(0,math.pi); ca,sa=math.cos(an),math.sin(an)
    p=[(cx+ca*L*u-sa*Wd*v,cy+sa*L*u+ca*Wd*v) for u,v in((-1,0),(-.4,.8),(.4,.8),(1,0),(.4,-.8),(-.4,-.8))]; col=[(112,84,44),(138,104,52),(92,66,38),(156,128,58),(120,96,60),(84,70,44)][rs.integers(6)]; col=tuple(int(q*rs.uniform(.62,.9)) for q in col)
    if 0<cx<N*S and 0<cy<N*S: d.polygon(p,fill=col); da.polygon(p,fill=255)
im=im.resize((N,N),Image.LANCZOS); a=np.asarray(al.resize((N,N),Image.LANCZOS))/255*edge(N,N,.08); save("decal_leaves",np.asarray(im).astype(float),a*.92)
# grit and dust washed to the edge of a road: pale, repeats along its length
n=noise(.7,128,1024); y=np.mgrid[0:128,0:1024][0]/127; a=np.clip((n-.45)*3,0,1)*np.clip(1-y,0,1)**1.2*(.4+.6*noise(1.8,128,1024)); a[-6:]=0; save("decal_grit",(150,144,130),a*.5)
# ---- second round (user, 2026-12-19: "do the rest of the ideas") ----
# big soft patches that break up lawns and fields: dry straw-coloured grass, and ground worn to dirt
for k in range(2):
    n=.55*noise(2.4,N)+.45*noise(1.3,N); y,x=np.mgrid[0:N,0:N]/N-.5; r=np.hypot(x,y)*2; a=np.clip((n-.3-.5*r**2)*3,0,1)*edge(N,N,.2)*(.6+.4*noise(.7,N)); save(f"decal_dry_{'ab'[k]}",np.array((132,128,70.))[None,None]*(.85+.3*noise(.6,N))[...,None],a*.42)
n=.5*noise(2.2,N)+.5*noise(1.1,N); y,x=np.mgrid[0:N,0:N]/N-.5; r=np.hypot(x,y)*2; a=np.clip((n-.34-.55*r**2)*4,0,1)*edge(N,N,.2)*(.5+.5*noise(.5,N)); save("decal_worn",np.array((104,90,70.))[None,None]*(.8+.4*noise(.6,N))[...,None],a*.8)
n=.5*noise(2.0,N)+.5*noise(.9,N); y,x=np.mgrid[0:N,0:N]/N-.5; r=np.hypot(x,y)*2; a=np.clip((n-.42-.5*r**2)*5,0,1)*edge(N,N,.15)*(.4+.6*noise(.4,N)); save("decal_moss",np.array((62,84,40.))[None,None]*(.75+.5*noise(.5,N))[...,None],a*.6)
# a far line of shelter-belt trees, cut out against the sky; repeats along its length. Stands in front of the plain dark boxes at the edges of the map
W_,H_=2048,512; S=2; im=Image.new("RGB",(W_*S,H_*S),(30,44,26)); al=Image.new("L",(W_*S,H_*S),0); d=ImageDraw.Draw(im); da=ImageDraw.Draw(al); rs=np.random.default_rng(13); base=H_*S
da.rectangle([0,int(base*.42),W_*S,base],fill=255)
for layer,(col,hmin,hmax,cnt) in enumerate((((26,38,24),.55,.98,70),((34,50,28),.45,.86,90),((44,62,34),.35,.7,90))):
    for k in range(cnt):
        cx=rs.uniform(0,W_*S); h=base*rs.uniform(hmin,hmax); w=h*rs.uniform(.16,.34); kind=rs.random(); cc=tuple(int(q*rs.uniform(.8,1.2)) for q in col)
        for dx in(-W_*S,0,W_*S):                                                      # drawn three times so the picture repeats without a seam
            x=cx+dx
            if kind<.55: p=[(x-w/2,base),(x-w*.42,base-h*.55),(x-w*.2,base-h*.86),(x,base-h),(x+w*.2,base-h*.86),(x+w*.42,base-h*.55),(x+w/2,base)]; d.polygon(p,fill=cc); da.polygon(p,fill=255)        # conifer / macrocarpa
            else: e=[x-w*.7,base-h,x+w*.7,base-h*.35]; d.ellipse(e,fill=cc); da.ellipse(e,fill=255); d.rectangle([x-w*.5,base-h*.5,x+w*.5,base],fill=cc)                                           # round crown
im=im.filter(ImageFilter.GaussianBlur(5)).resize((W_,H_),Image.LANCZOS); a=np.asarray(al.filter(ImageFilter.GaussianBlur(7)).resize((W_,H_),Image.LANCZOS))/255
clump=noise(1.5,H_,W_); fine_=noise(.6,H_,W_); a=a+(clump-.5)*.5+(fine_-.5)*.25                       # ragged, leafy outline instead of clean shapes
g=np.asarray(im).astype(float); g=g*.45+g.mean(2,keepdims=True)*.55*np.array((.8,1.,.72))             # pull the colours together: one dark belt, not a row of different trees
c=g*1.75*(.45+1.1*clump)[...,None]*(.8+.4*fine_)[...,None]*(.7+.45*np.linspace(1,0,H_)[:,None,None])
os.makedirs(R+"treeline",exist_ok=True); Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(R+"treeline/color.png"); Image.fromarray(((a>.5)*255).astype(np.uint8)).save(R+"treeline/alpha.png")
Image.new("RGB",(W_,H_),(128,128,255)).save(R+"treeline/normal.png"); Image.new("L",(W_,H_),235).save(R+"treeline/rough.png"); json.dump(dict(alphatest=True,onesided=True,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"),open(R+"treeline/texture.json","w"),indent=1); print("made treeline")
