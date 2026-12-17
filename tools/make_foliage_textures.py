"""Cut-out sprig textures for trees, hedges and bushes: four different leafy twigs per 1024 sheet. Writes shared/textures/sprig_*. Original artwork, drawn here."""
import json, math, os, random; import numpy as np; from PIL import Image, ImageDraw, ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+"/../shared/textures/"; S=1024   # drawn at 2x, quadrant = 1024 px, saved at 512
def sprig(rnd,col,n,ll,lw,stem,spread,var):
    """one twig growing from the bottom middle; returns RGB, alpha, height"""
    im=Image.new("RGB",(S,S),tuple(int(c*.72) for c in col)); al=Image.new("L",(S,S),0); hm=Image.new("L",(S,S),0); d,a,h=ImageDraw.Draw(im),ImageDraw.Draw(al),ImageDraw.Draw(hm); T=[]
    def twig(x,y,ang,ln,w,depth):
        for k in range(9):
            x2,y2=x+math.sin(ang)*ln/9,y-math.cos(ang)*ln/9; T.append((x,y,x2,y2,w)); 
            if depth and k>0: 
                for s in(-1,1):
                    if rnd.random()<.8: twig(x2,y2,ang+s*rnd.uniform(.5,1.05),ln*rnd.uniform(.32,.55)*(1-k*.05),w*.6,depth-1)
            x,y,ang=x2,y2,ang+rnd.uniform(-.14,.14)
    twig(S/2,S*.97,rnd.uniform(-.12,.12),S*.84,9,2)
    for x,y,x2,y2,w in T: d.line((x,y,x2,y2),fill=stem,width=max(2,int(w))); a.line((x,y,x2,y2),fill=255,width=max(2,int(w))); h.line((x,y,x2,y2),fill=70,width=max(2,int(w)))
    L=[]
    while len(L)<n:
        x,y,x2,y2,w=rnd.choice(T); x,y=x+rnd.gauss(0,spread),y+rnd.gauss(0,spread); r=math.hypot((x-S/2)/(S*.47),(y-S*.48)/(S*.47))
        if r<1-.08*rnd.random(): L.append((x,y,math.atan2(x2-x,-(y2-y))+rnd.uniform(-1.1,1.1)))
    for i,(x,y,ang) in enumerate(L):
        t=i/n; l,w=ll*rnd.uniform(.75,1.2),lw*rnd.uniform(.75,1.2); q=(.52+.62*t)*rnd.uniform(1-var,1+var); warm=rnd.uniform(-.07,.07); c=tuple(int(max(0,min(255,v*q*(1+warm*s)))) for v,s in zip(col,(1.3,.3,-1))); ca,sa=math.sin(ang),-math.cos(ang)
        P=[(u*l,math.sin(math.pi*min(1,u*1.02)**.8)*w/2*s) for s,us in((1,(0,.12,.28,.45,.62,.8,.93,1)),(-1,(.93,.8,.62,.45,.28,.12))) for u in us]; Q=[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in P]
        d.polygon(Q,fill=c); a.polygon(Q,fill=255); h.polygon(Q,fill=int(90+150*t))
        half=[(x,y)]+[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in P[1:8]]; d.polygon(half,fill=tuple(int(v*.87) for v in c)); d.line((x,y,x+l*.92*ca,y+l*.92*sa),fill=tuple(min(255,int(v*1.16)) for v in c),width=2)
    return [m.resize((S//2,S//2),Image.LANCZOS) for m in(im,al,hm)]
def make(name,col,n,ll,lw,stem=(84,70,54),spread=26,var=.14,seed=1):
    rnd=random.Random(seed); C,A,H=Image.new("RGB",(S,S)),Image.new("L",(S,S)),Image.new("L",(S,S))
    for k in range(4):
        for m,o in zip((C,A,H),sprig(rnd,col,n,ll,lw,stem,spread,var)): m.paste(o,(k%2*S//2,k//2*S//2))
    o=R+name; os.makedirs(o,exist_ok=True); h=np.asarray(H.filter(ImageFilter.GaussianBlur(1.2)))/255.; dx,dy=(np.roll(h,-1,1)-np.roll(h,1,1))*1.6,(np.roll(h,-1,0)-np.roll(h,1,0))*1.6; nn=np.dstack([-dx,dy,np.ones_like(h)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    C.save(o+"/color.png"); A.save(o+"/alpha.png"); Image.fromarray(((nn/2+.5)*255).astype(np.uint8)).save(o+"/normal.png"); Image.new("L",(S,S),190).save(o+"/rough.png")
    json.dump(dict(alphatest=True,onesided=True,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"),open(o+"/texture.json","w"),indent=1); print(name,"cover %.2f"%(np.asarray(A).mean()/255))
if __name__=="__main__":
    make("sprig_big",(92,116,50),420,92,44,seed=1); make("sprig_tree",(108,116,54),330,96,34,(120,110,92),seed=2); make("sprig_maroon",(92,44,40),380,90,50,(60,42,36),seed=3)
    make("sprig_yellow",(140,142,58),420,88,36,seed=4); make("sprig_fern",(70,94,44),430,96,42,seed=5); make("sprig_hedge",(80,102,48),460,84,42,(84,64,48),seed=6); make("sprig_dark",(50,66,38),1100,74,17,(70,54,40),spread=20,seed=7)
