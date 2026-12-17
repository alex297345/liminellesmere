"""Original tileable textures for the school, coloured from the walkthrough video. Re-running overwrites them."""
import numpy as np, os, json, math; from PIL import Image, ImageDraw
import sys; R="../shared/textures/"; N=1024; rng=np.random.default_rng(11)
def noise(beta,sx=1,sy=1,n=N):
    f=np.fft.fft2(rng.normal(size=(n,n))); kx=np.fft.fftfreq(n)[None]*n*sx; ky=np.fft.fftfreq(n)[:,None]*n*sy; k=np.hypot(kx,ky); k[0,0]=1; a=np.real(np.fft.ifft2(f/k**beta)); lo,hi=np.percentile(a,[1,99]); return np.clip((a-lo)/(hi-lo),0,1)
def save(name,c,h,r,s,**m):
    os.makedirs(R+name,exist_ok=True); g=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    g(c).save(R+name+"/color.png"); g(n/2+.5).save(R+name+"/normal.png"); g(np.broadcast_to(r,h.shape)).save(R+name+"/rough.png"); json.dump(m,open(R+name+"/texture.json","w"),indent=1)
y,x=np.mgrid[0:N,0:N]/N; rgb=lambda *v:np.array(v)/255; W=dict(tf2_surfaceprop="Wood",cs2_surfaceprop="wood"); C=dict(tf2_surfaceprop="Concrete",cs2_surfaceprop="concrete"); M=dict(tf2_surfaceprop="Metal",cs2_surfaceprop="metal")
tint=lambda col,v:np.array(col)[None,None]*v[...,None]
# painted surfaces
d=noise(1.6); g=noise(.6); save("painted_red",tint(rgb(128,38,44),.9+.14*d+.05*g),.08*g,.5+.15*g,3,**W)
save("cream_panel",tint(rgb(226,218,196),.93+.07*d+.03*g),.04*g,.6+.1*g,2,**W); save("white_paint",tint(rgb(232,232,226),.95+.05*g),.04*g,.45+.1*g,2,**W)
w=np.sin(x*2*np.pi*16); w=np.sign(w)*np.abs(w)**.45; save("cream_ribbed",tint(rgb(222,215,194),.9+.07*w+.05*d),.5+.5*w*.5,.6+.1*g,5,**M)
# brick paving: 64 units per repeat, 8 courses
H=np.zeros((N,N)); Cc=np.zeros((N,N,3)); pal=[rgb(150,120,102),rgb(142,114,98),rgb(158,126,106),rgb(134,110,98),rgb(160,136,118),rgb(146,122,108)]
fine=noise(.7); wob=noise(1.5)*.012
for r in range(8):
    k=6; off=.5*(r%2)
    for c in range(k):
        u=((x+wob)*k-off-c+1.5)%k-1.5+0; u=u-.5; v=((y+wob)*8-r+1.5)%8-1.5-.5; q=np.maximum(np.abs(u)*(8/k)/1-(.5*8/k-.14),0)**2+np.maximum(np.abs(v)-.36,0)**2; e=np.clip((.125-np.sqrt(q))/.07,0,1); e[(np.abs(u)>.5)|(np.abs(v)>.5)]=0
        t=rng.uniform(.93,1.07); p=pal[rng.integers(len(pal))]*t if rng.random()>.06 else rgb(176,160,146); m=e>H; Cc[m]=(p*(.82+.3*fine[...,None]))[m]; H=np.maximum(H,e)
Cc=Cc*H[...,None]**.6+rgb(92,80,68)*(1-H[...,None]**.6)*(.7+.5*fine[...,None]); save("brick_paver",Cc,.8*H+.1*fine,.82+.1*fine,9,**C)
# concrete, asphalt
a=noise(.35); sp=noise(.05); save("concrete_agg",tint(rgb(132,128,119),.78+.2*a+.16*(sp-.5)+.12*d),.25*a+.2*sp,.88,3,**C); d2=noise(1.8)
save("asphalt",tint(rgb(88,85,82),.8+.12*d2+.22*(noise(.1)-.5)+.14*a),.3*a,.9,3,**C)
# woodchips
im=Image.new("RGB",(N,N),(44,34,28)); hm=Image.new("L",(N,N),0); di,dh=ImageDraw.Draw(im),ImageDraw.Draw(hm); ch=[(128,104,84),(150,128,106),(104,82,66),(172,152,130),(88,70,58),(138,120,104)]
for i in range(5200):
    cx,cy=rng.uniform(0,N,2); L=rng.uniform(14,52); B=rng.uniform(4,11); t=rng.uniform(0,math.pi); ca,sa=math.cos(t),math.sin(t); q=rng.uniform(.7,1.12); col=tuple(int(v*q) for v in ch[rng.integers(6)]); z=int(60+190*i/5200)
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if -60<cx+ox<N+60 and -60<cy+oy<N+60: P=[(cx+ox+a1*ca-b1*sa,cy+oy+a1*sa+b1*ca) for a1,b1 in((-L/2,-B/2),(L/2*.9,-B/2),(L/2,B/2),(-L/2*.8,B/2))]; di.polygon(P,fill=col); dh.polygon(P,fill=z)
hh=np.asarray(hm)/255; save("woodchip",np.asarray(im)/255*(.85+.25*a[...,None]),hh,.92,2.5,tf2_surfaceprop="Dirt",cs2_surfaceprop="dirt")
# canvas, timbers, metal, leaves
wv=.5+.25*np.sin(x*2*np.pi*128)+.25*np.sin(y*2*np.pi*128); cl=dict(tf2_surfaceprop="Default",cs2_surfaceprop="cloth",glow=.42)
for n,c in(("canvas_red",(196,74,60)),("canvas_teal",(44,146,164))): save(n,tint(rgb(*c),.84+.08*wv+.14*d),.2*wv,.85,2,**cl)
gr=noise(1.1,.12,1.8); save("timber_green",tint(rgb(70,78,66),.68+.5*gr),.4*gr,.8,4,**W); save("timber_brown",tint(rgb(112,80,62),.68+.5*gr),.4*gr,.8,4,**W)
save("green_paint",tint(rgb(38,104,66),.9+.12*g),.05*g,.45,2,**M); save("galvanised",tint(rgb(146,150,152),.86+.14*noise(1.2)+.06*g),.06*g,.42+.15*g,2,metal=0,**M)
lf=noise(1.0,.1,1.6); save("leaf_green",tint(rgb(96,122,62),.6+.7*lf),.2*lf,.6,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"); save("flower_red",tint(rgb(188,44,32),.75+.4*lf),.2*lf,.6,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
# window: dark glass, sky glow at the top, pleated curtain on the left third
cu=np.clip((.36+.03*np.sin(y*7)-x)/.02,0,1); pl=.55+.3*np.sin(x*2*np.pi*22+np.sin(y*4))+.12*noise(1.2,1.5,.1); dk=tint(rgb(34,42,50),.7+.7*noise(2.0)); sky=np.clip((.4-y)*2,0,1)[...,None]*rgb(84,110,138)*.6
save("window_glass",(dk+sky)*(1-cu[...,None])+(rgb(186,188,178)*pl[...,None]*.72+sky*.35)*cu[...,None],np.zeros((N,N)),np.full((N,N),.08),0,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
# hall: blue pleated curtains behind glass, pale glass, glossy tree leaves, blue plastic
pl=.5+.34*np.sin(x*2*np.pi*14+1.1*np.sin(y*3+x*6))+.16*noise(1.2,1.6,.1); sk=np.clip((.55-y)*1.6,0,1)[...,None]*rgb(150,172,200)*.28
save("window_blue",tint(rgb(92,112,166),.45+.75*pl)+sk,np.zeros((N,N)),np.full((N,N),.1),0,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
save("glass_pale",tint(rgb(96,108,112),.62+.5*noise(2.0))+sk,np.zeros((N,N)),np.full((N,N),.08),0,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
save("leaf_tree",tint(rgb(132,142,58),.62+.65*lf),.2*lf,.45,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"); save("plastic_blue",tint(rgb(24,74,168),.9+.12*g),.04*g,.4,2,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic")
# north side: lawn with daisies, grey decking, chain-link (see-through), dark paints, big-tree leaves
bl=noise(.55,1,.5); pt=noise(1.7); gc=tint(rgb(98,124,48),.5+.62*bl)*(1-pt[...,None]*.18)+tint(rgb(150,146,84),.5+.5*bl)*(np.clip(pt-.72,0,1)[...,None]*1.1)
dm=np.zeros((N,N))
for _ in range(170): a0,b0=rng.integers(4,N-4,2); dm[a0-1:a0+2,b0-1:b0+2]=1
save("grass_lawn",gc*(1-dm[...,None])+rgb(226,226,214)*dm[...,None],.5*bl,.95,3,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
bd=x*8%1; gp=np.clip((np.abs(bd-.5)-.47)/.015,0,1); gv=.5+.5*np.sin(x*2*np.pi*64); g2=noise(1.1,1.4,.12); save("deck_grey",tint(rgb(134,128,118),(.66+.4*g2)*(1-.8*gp)*(.9+.1*gv)),.5*(1-gp)+.12*gv,.85,5,**W)
save("roof_yellow",tint(rgb(206,192,104),.84+.1*w+.1*d),.5+.25*w,.6+.1*g,5,**M); save("timber_grey",tint(rgb(158,150,136),.66+.5*gr),.4*gr,.85,4,**W); save("paint_darkgreen",tint(rgb(44,64,52),.88+.16*d+.06*g),.06*g,.6,2,**W); save("plastic_dark",tint(rgb(40,44,46),.9+.12*g),.04*g,.5,2,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic"); save("plastic_yellow",tint(rgb(226,184,26),.9+.12*g),.04*g,.45,2,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic"); save("plastic_green",tint(rgb(30,84,52),.9+.12*g),.04*g,.5,2,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic")
save("leaf_big",tint(rgb(116,152,50),.6+.75*lf),.2*lf,.55,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"); save("leaf_dark",tint(rgb(50,66,34),.55+.7*lf),.2*lf,.65,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
u1=((x+y)*16)%1; u2=((x-y)*16)%1; wr=np.minimum(np.minimum(u1,1-u1),np.minimum(u2,1-u2)); sh=np.clip(1-wr/.085,0,1); save("chainlink",tint(rgb(120,128,126),.55+.5*sh),sh,.5,3,alphatest=True,tf2_surfaceprop="chainlink",cs2_surfaceprop="metal"); Image.fromarray(((wr<.075)*255).astype(np.uint8)).save(R+"chainlink/alpha.png")
# centre: shade sail, grey corrugated sheet, hedge and maple leaves
save("canvas_cream",tint(rgb(204,192,168),.86+.06*wv+.12*d),.2*wv,.85,2,**cl)
cw=.5+.5*np.sin(x*2*np.pi*10); save("corrugated_grey",tint(rgb(172,170,162),.62+.32*cw+.14*noise(1.3)),cw,.6,9,**M)
for n_,a_,b_ in(("leaf_hedge",(104,134,56),(136,84,62)),("leaf_maroon",(92,44,40),(70,48,38))): mx=np.clip((noise(.9)-.56)*4,0,1)[...,None]; save(n_,(rgb(*a_)*(1-mx)+rgb(*b_)*mx)*(.55+.75*lf[...,None]),.2*lf,.6,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
# asphalt court: green-painted seat timber, yellow-green and dark red foliage, stone
save("paint_seatgreen",tint(rgb(62,98,76),.72+.4*gr),.3*gr,.65,3,**W)
save("leaf_yellow",tint(rgb(160,168,58),.58+.7*lf),.2*lf,.55,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass"); save("leaf_fern",tint(rgb(82,112,44),.55+.7*lf),.2*lf,.6,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
save("stone",tint(rgb(146,142,130),.6+.5*noise(1.0)),noise(1.0),.9,8,**C)
# grey concrete blocks: 64 units per repeat = two blocks long, four courses
r_=np.floor(y*4); bx=(x*2+.5*(r_%2))%1; by=(y*4)%1; jn=np.clip(np.maximum(np.abs(bx-.5)-.478,(np.abs(by-.5)-.455)*.5)/.008,0,1); tn=np.random.default_rng(3).uniform(.86,1.08,(4,3)); bt=tn[r_.astype(int)%4,np.floor(x*2+.5*(r_%2)).astype(int)%2]; rf=noise(.4)
save("concrete_block",tint(rgb(138,134,124),bt*(.8+.26*rf)*(.9+.14*noise(1.7))*(1-.22*jn)),.25*rf+.6*(1-jn),.92,5,**C)
# the grey decking turned a quarter, for ramps whose boards run across
for f_ in("color","rough"): Image.open(R+"deck_grey/"+f_+".png").transpose(Image.ROTATE_90).save((os.makedirs(R+"deck_across",exist_ok=True) or R+"deck_across/"+f_+".png"))
nn=np.asarray(Image.open(R+"deck_grey/normal.png").transpose(Image.ROTATE_90)).copy(); nn=np.dstack([255-nn[...,1],nn[...,0],nn[...,2]]); Image.fromarray(nn).save(R+"deck_across/normal.png"); json.dump(W,open(R+"deck_across/texture.json","w"),indent=1)
# red-brown fence boards laid on the diagonal: 64 units per repeat
q_=((x-y)*6)%1; b_=np.floor((x-y)*6).astype(int)%6; gp=np.clip((np.abs(q_-.5)-.455)/.02,0,1); tb=np.array([.92,1.05,.86,1.0,1.1,.9])[b_]
save("boards_diagonal",tint(rgb(112,58,46),tb*(.74+.42*noise(1.2))*(1-.78*gp)),.5*(1-gp)+.15*noise(.8),.82,5,**W)
# weathered dark paving; grey-green flax leaves with a pale edge
save("paving_dark",tint(rgb(112,107,99),(.74+.22*noise(.4)+.14*noise(1.8))),.25*noise(.35),.9,3,**C)
ed=np.clip((np.abs(x*8%1-.5)-.4)/.06,0,1)[...,None]; save("leaf_flax",tint(rgb(112,132,92),.62+.6*lf)*(1-ed*.5)+rgb(190,192,150)*ed*.5,.2*lf,.5,2,tf2_surfaceprop="Grass",cs2_surfaceprop="grass")
# courtyards: red roofing, faded mural on steel sheet, honey plywood, gravel, blue-grey roof tiles
save("roof_red",tint(rgb(176,92,82),.84+.1*w+.1*d),.5+.25*w,.6+.1*g,5,**M)
m1,m2,m3=noise(1.5,1,.35),noise(1.2,.5,1.6),noise(1.8); st=np.clip(noise(1.1,2.2,.12),0,1); ml=rgb(158,164,168)*(1-m1[...,None])+rgb(128,140,152)*m1[...,None]; ml=ml*(1-.35*np.clip(m2-.55,0,1)[...,None]*2)+rgb(196,200,198)*(np.clip(m3-.6,0,1)[...,None]*1.1); sh_=np.clip((np.abs((x*4)%1-.5)-.485)/.01,0,1)
save("mural_faded",ml*(.72+.4*st[...,None])*(1-.4*sh_[...,None]),.15*st+.4*(1-sh_),.75,3,**M)
save("ply_honey",tint(rgb(206,164,96),.78+.36*noise(1.3,1.8,.2)+.08*(noise(.5)-.5)),.12*noise(1.2,1.6,.2),.6,2,**W)
gv_=noise(.75); g3=noise(.3); save("gravel",tint(rgb(142,138,132),.55+.62*gv_+.3*(g3-.5)),.7*gv_+.2*g3,.92,7,**C)
ty=(y*16)%1; tx=(x*10+.5*(np.floor(y*16)%2))%1; save("roof_slate",tint(rgb(92,104,126),(.72+.3*ty)*(.88+.2*noise(1.0))*(1-.35*np.clip((np.abs(tx-.5)-.46)/.03,0,1))),.6*ty,.7,5,**C)
save("guard_green",tint(rgb(132,190,166),.9+.12*g),.04*g,.5,2,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic")
save("paint_schoolblue",tint(rgb(34,62,136),.9+.1*d+.05*g),.08*g,.5,2,**C); save("paint_panelgreen",tint(rgb(32,160,92),.92+.08*d),.05*g,.5,2,**W)
# classrooms: clear glass, varnished timber, carpets, boards, laminates
save("glass_clear",tint(rgb(176,200,206),.96+.04*d),np.zeros((N,N)),.06,0,opacity=.14,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
wg=noise(1.15,.14,1.9); wk=noise(1.5,.3,1.2); save("wood_orange",tint(rgb(184,112,58),.74+.3*wg+.16*wk),.15*wg,.42,2,**W); save("wood_beam",tint(rgb(98,62,42),.66+.42*wg),.3*wg,.7,3,**W); save("laminate_brown",tint(rgb(122,84,62),.84+.16*wk+.05*g),.03*g,.35,1,**W)
CP=dict(tf2_surfaceprop="carpet",cs2_surfaceprop="carpet"); cf=noise(.25); cg=noise(1.7)
for n_,c_ in(("carpet_brown",(98,62,54)),("carpet_charcoal",(74,72,76)),("felt_blue",(38,72,150)),("felt_black",(40,42,46))): save(n_,tint(rgb(*c_),.74+.34*cf+.16*cg),.5*cf,.97,3,**CP)
save("lino_terracotta",tint(rgb(146,82,66),.88+.1*d+.06*(noise(.2)-.5)),.02*g,.28,1,**C); save("ceiling_white",tint(rgb(226,226,218),.94+.06*d),.03*g,.8,1,**W)
save("laminate_blue",tint(rgb(52,66,112),.92+.08*d),.02*g,.32,1,**W); save("laminate_white",tint(rgb(208,206,196),.95+.05*d),.02*g,.35,1,**W); save("plastic_chairblue",tint(rgb(62,78,148),.92+.1*d),.05*g,.45,1,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic")
pl_=.5+.5*np.sin(x*2*np.pi*12+.8*np.sin(y*3)); save("curtain_grey",tint(rgb(126,132,146),.5+.5*pl_),pl_,.95,5,**cl); save("curtain_rose",tint(rgb(206,150,134),.56+.46*pl_),pl_,.95,5,**cl)
# dartboard: rings and wedges in the middle of the picture
dx_,dy_=x-.5,y-.5; rr=np.hypot(dx_,dy_)*2; aa=(np.arctan2(dy_,dx_)/(2*np.pi)*20+.5)%20; od=(aa.astype(int)%2)[...,None]; base=rgb(34,34,34)*(1-od)+rgb(214,196,152)*od; ring=((rr>.40)&(rr<.45)|(rr>.68)&(rr<.74))[...,None]; col_=rgb(40,112,60)*od+rgb(176,44,40)*(1-od); dc=base*(1-ring)+col_*ring; dc=np.where((rr>.74)[...,None],rgb(24,24,26),dc); dc=np.where((rr<.09)[...,None],rgb(40,112,60),dc); dc=np.where((rr<.04)[...,None],rgb(176,44,40),dc); save("dartboard",dc*(.9+.1*g[...,None]),.1*g,.8,1,**W)
# a sheet of wall posters, four across and two down
pi=Image.new("RGB",(N,N),(236,234,226)); pd=ImageDraw.Draw(pi); pr=np.random.default_rng(8)
for i in range(4):
    for j in range(2):
        X_,Y_=i*256,j*512; bg=tuple(int(v) for v in pr.integers(70,235,3)); pd.rectangle((X_+4,Y_+4,X_+251,Y_+507),fill=bg); pd.rectangle((X_+24,Y_+30,X_+231,Y_+70),fill=(250,250,244)); sh=tuple(int(v) for v in pr.integers(20,200,3)); [pd.ellipse,pd.rectangle][(i+j)%2]((X_+50,Y_+110,X_+205,Y_+300),fill=sh)
        for q in range(7): pd.rectangle((X_+26,Y_+330+q*22,X_+26+int(pr.integers(90,205)),Y_+340+q*22),fill=(245,245,240) if sum(bg)<380 else (40,40,50))
save("posters",np.asarray(pi)/255,np.zeros((N,N)),.6,0,**W)
kb=np.ones((N,N,3))*rgb(236,234,226); ky=(x*21)%1; kb=np.where((np.minimum(ky,1-ky)<.04)[...,None],rgb(90,90,90),kb); k7=(x*21).astype(int)%7; bk=(y<.6)&(np.abs(ky-1)<.3)&np.isin(k7,(0,1,3,4,5))|(y<.6)&(ky<.3)&np.isin((x*21-1).astype(int)%7,(0,1,3,4,5)); kb=np.where(bk[...,None],rgb(26,26,28),kb); save("piano_keys",kb,np.zeros((N,N)),.4,0,tf2_surfaceprop="Plastic",cs2_surfaceprop="plastic")
# library and office: cardboard, upholstery, shelf wood, glowing tube and exit sign, vending front
save("cardboard",tint(rgb(176,134,92),.86+.14*noise(1.4)+.1*(noise(.2)-.5)),.08*noise(.3),.85,2,**W); save("upholstery_green",tint(rgb(74,98,82),.74+.34*cf+.16*cg),.5*cf,.95,3,**CP); save("upholstery_gold",tint(rgb(176,128,14),.74+.34*cf+.16*cg),.5*cf,.95,3,**CP); save("upholstery_sky",tint(rgb(126,192,234),.74+.34*cf+.16*cg),.5*cf,.95,3,**CP); save("upholstery_red",tint(rgb(146,56,50),.74+.34*cf+.16*cg),.5*cf,.95,3,**CP)
save("light_glow",np.ones((N,N,3))*rgb(252,250,238),np.zeros((N,N)),.5,0,glow=.95,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
ei=Image.new("RGB",(N,N),(18,120,64)); ImageDraw.Draw(ei).text((N/2,N/2),"EXIT",font=__import__("PIL.ImageFont",fromlist=["x"]).truetype("C:/Windows/Fonts/arialbd.ttf",400),fill=(246,250,246),anchor="mm"); save("exit_sign",np.asarray(ei)/255,np.zeros((N,N)),.5,0,glow=.7,**W)
vi=Image.new("RGB",(N,N),(24,30,44)); vd=ImageDraw.Draw(vi); vr=np.random.default_rng(14)
for j in range(6):
    vd.rectangle((40,150+j*130,740,156+j*130),fill=(170,174,180))
    for i in range(7): c_=tuple(int(q) for q in vr.integers(60,250,3)); vd.rectangle((56+i*98,60+j*130,128+i*98,148+j*130),fill=c_); vd.rectangle((66+i*98,84+j*130,118+i*98,108+j*130),fill=(245,245,240))
vd.rectangle((800,60,980,300),fill=(60,70,90)); vd.rectangle((820,90,960,140),fill=(120,220,140)); vd.rectangle((820,360,960,620),fill=(190,194,200)); vd.rectangle((60,880,740,980),fill=(12,14,20)); save("vending_front",np.asarray(vi)/255,np.zeros((N,N)),.3,0,glow=.5,tf2_surfaceprop="Glass",cs2_surfaceprop="glass")
from PIL import ImageFont
T="painted_red cream_panel white_paint cream_ribbed brick_paver concrete_agg asphalt woodchip canvas_red canvas_teal timber_green timber_brown green_paint galvanised leaf_green window_glass".split(); O=Image.new("RGB",(8*230,460))
for i,n in enumerate(T): O.paste(Image.open(R+n+"/color.png").resize((228,228)),((i%8)*230,i//8*230)); ImageDraw.Draw(O).text(((i%8)*230+5,i//8*230+4),n,fill="yellow")
O.save(sys.argv[1])
