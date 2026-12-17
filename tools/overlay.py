import numpy as np, json, sys; from PIL import Image, ImageDraw, ImageFont; import vmapgeo as G; from paths import *
SC=sys.argv[1]; s=5.83; px=lambda x,y:((437.5-x)/s+1072,(y-194)/s+1371)       # map units -> mosaic pixels (the map is turned 180 degrees)
I=Image.open("../reference/aerial/mosaic.png").convert("RGB"); d=ImageDraw.Draw(I); f=ImageFont.truetype("arialbd.ttf",22)
els=G.load(f"{CS_CONTENT}/maps/the.vmap"); W=next(e for e in els if e.type=="CMapWorld")
for m,_ in G.walk(W):
    if m.type!="CMapMesh": continue
    v,fs=G.mesh(m); a,b=v.min(0),v.max(0); e=b-a
    if a[2]>110 and e[0]*e[1]>30000 and b[2]<500 and m["nodeID"] not in(1667,3131,3132): P=[px(*p) for p in((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]; d.polygon(P,outline=(255,0,40),width=4)
    elif b[2]>100 and a[2]<40 and min(e[:2])<24 and max(e[:2])>150: d.rectangle((*map(min,zip(px(a[0],a[1]),px(b[0],b[1]))),*map(max,zip(px(a[0],a[1]),px(b[0],b[1])))),outline=(0,230,255),width=2)
for k in range(0,2712,200): d.line((k,0,k,2513),fill=(255,255,255),width=1); d.text((k+3,2),str(k),font=f,fill=(255,255,0))
for k in range(0,2513,200): d.line((0,k,2712,k),fill=(255,255,255),width=1); d.text((2,k+3),str(k),font=f,fill=(255,255,0))
I.save(SC+"/ov.png"); I.crop((150,200,1900,1300)).save(SC+"/ov1.png"); I.crop((150,1000,1900,2350)).save(SC+"/ov2.png")
