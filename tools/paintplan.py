"""Flat, to-scale plan for marking up in Paint. Real north up. 0.6 px per unit.  map x = 2150 - px/0.6,  map y = -2740 + (py-60)/0.6"""
import sys, math, re, numpy as np; from PIL import Image, ImageDraw, ImageFont; import vmapgeo as G; from paths import *
K=.6; X1,X0,Y0,Y1=2150,-1250,-2740,-640; TOP=60; W,H=int((X1-X0)*K),int((Y1-Y0)*K)+TOP; P=lambda x,y:((X1-x)*K,(y-Y0)*K+TOP); F=lambda n,b=1:ImageFont.truetype("arialbd.ttf" if b else "arial.ttf",n)
I=Image.new("RGB",(W,H),(205,205,203)); d=ImageDraw.Draw(I)
els=G.load(f"{CS_CONTENT}/maps/the_school.vmap"); Wd=next(e for e in els if e.type=="CMapWorld"); faces=[]; roofs=[]; covers=[]; props=[]
COL=[("grass",(176,212,140)),("woodchip",(196,164,130)),("deck_grey",(214,190,156)),("concrete",(224,223,218)),("asphalt",(205,205,203)),("white_paint",(250,250,250)),("timber",(170,140,108)),("galvan",(140,146,152)),("painted_red",(176,60,64)),("carpet|wood",(232,222,200))]
for e,ps in G.walk(Wd):
    if e.type=="CMapMesh" and not any(G.cls(q).startswith("func_") for q in ps):
        v,fs=G.mesh(e); a,b=v.min(0),v.max(0)
        if b[0]<X0 or a[0]>X1 or b[1]<Y0 or a[1]>Y1 or any("sky" in m for _,m in fs): continue
        big=(b-a)[0]*(b-a)[1]
        if a[2]>120 and big>15000:
            (covers if e["nodeID"] in(5357,5358,8265) or any("corrugated_grey" in m for _,m in fs) else roofs).append((a,b)); continue
        for l,m in fs:
            n=G.normal(v,l); z=v[l][:,2].mean()
            if n[2]>.5*np.linalg.norm(n) and z<100: faces.append((z,[P(*p[:2]) for p in v[l]],next((c for r,c in COL if re.search(r,m)),(215,213,208))))
    elif G.cls(e).startswith("prop_"): props.append((e["entity_properties"]["model"].split("/")[-1][:-5],e["origin"],e["angles"][1]))
for z,p,c in sorted(faces,key=lambda t:t[0]): d.polygon(p,fill=c)
def rot(x,y,a,w,l): a=math.radians(a); return [P(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in((-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2))]
for n,(x,y,z),a in props:
    if n=="hedge_block": d.polygon(rot(x,y,a,84,110),fill=(110,150,84),outline=(70,104,54))
    elif n=="picnic_table_long": d.polygon(rot(x,y,a,78,86),fill=(160,122,86),outline=(96,70,48))
    elif n=="picnic_table_oct": c=P(x,y); d.ellipse((c[0]-36,c[1]-36,c[0]+36,c[1]+36),fill=(160,122,86),outline=(96,70,48),width=2)
    elif n=="bin_blue": c=P(x,y); d.ellipse((c[0]-10,c[1]-10,c[0]+10,c[1]+10),fill=(40,90,200))
for a,b in roofs: p,q=P(b[0],a[1]),P(a[0],b[1]); d.rectangle((*p,*q),fill=(116,124,138),outline=(74,80,92),width=3)
for a,b in covers: p,q=P(b[0],a[1]),P(a[0],b[1]); d.rectangle((*p,*q),outline=(176,60,64),width=3)
for n,(x,y,z),a in props:                                                  # tree crowns as rings, so the ground under them stays visible
    r={"tree_big":250,"tree_maple":170,"tree_light":130,"tree_conifer":130}.get(n)
    if r: c=P(x,y); R=r*K; d.ellipse((c[0]-R,c[1]-R,c[0]+R,c[1]+R),outline=(60,130,50),width=3); d.ellipse((c[0]-7,c[1]-7,c[0]+7,c[1]+7),fill=(110,72,44))
s=[P(790+x,-1640+y) for x,y in((210,240),(273,-300),(-214,-310),(-290,215))]
for i in range(4):
    (ax,ay),(bx,by)=s[i],s[(i+1)%4]; L=math.hypot(bx-ax,by-ay)
    for t in np.arange(0,L,16): u,w=t/L,min(t+9,L)/L; d.line((ax+(bx-ax)*u,ay+(by-ay)*u,ax+(bx-ax)*w,ay+(by-ay)*w),fill=(150,120,60),width=3)
def lab(x,y,t,n=22,c=(20,20,20),bg=None):
    p=P(x,y); w=d.textlength(t,font=F(n)); 
    if bg: d.rectangle((p[0]-w/2-6,p[1]-n/2-5,p[0]+w/2+6,p[1]+n/2+7),fill=bg)
    d.text((p[0]-w/2,p[1]-n/2),t,font=F(n),fill=c)
wh=(255,255,255); lab(440,-1065,"LIBRARY",34,wh); lab(440,-2712,"CLASSROOM WING",24,wh); lab(-1195,-900,"HALL",24,wh); lab(440,-690,"YARD BUILDING",22,wh); lab(560,-2400,"Lawn",26,(50,96,40)); lab(620,-1600,"Deck",26,(96,70,40)); lab(800,-1790,"Shade sail",18,(130,100,40)); lab(1640,-2300,"Steel canopy",20,(150,40,44)); lab(1935,-1180,"Walkway",20,(150,40,44)); lab(-60,-1595,"Ramp",20); lab(-800,-2000,"Open asphalt",24,(80,80,80)); lab(821,-2062,"Handball court",19,(40,40,40),(250,250,250)); lab(1230,-2070,"Maple",18,(120,40,40)); lab(400,-2120,"Big tree",18,(40,100,36)); lab(135,-1400,"Entrance",18,wh)
d.rectangle((0,0,W,TOP),fill=(255,255,255)); d.text((14,14),"Centre of the school, from above. North is up, the same way round as your aerial photos.",font=F(25),fill=(20,20,20)); x=W-330; d.line((x,34,x+5*61*K,34),fill=(20,20,20),width=5); d.text((x+5*61*K+12,20),"5 metres",font=F(22),fill=(20,20,20))
I.save(sys.argv[1]); print(I.size)
