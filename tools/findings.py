import numpy as np, sys; from PIL import Image, ImageDraw, ImageFont, ImageEnhance; import vmapgeo as G; from paths import *
s=5.83; px=lambda x,y:((437.5-x)/s+1072,(y-194)/s+1371); mp=lambda X,Y:(round(437.5-(X-1072)*s),round(194+(Y-1371)*s))
I=ImageEnhance.Brightness(Image.open("../reference/aerial/mosaic.png").convert("RGB")).enhance(.86); d=ImageDraw.Draw(I); F=lambda n,b=1:ImageFont.truetype("arialbd.ttf" if b else "arial.ttf",n)
els=G.load(f"{CS_CONTENT}/maps/the.vmap"); W=next(e for e in els if e.type=="CMapWorld"); sk={1667,3131,3132,9153,9181,4549,4905}
for m,_ in G.walk(W):
    if m.type!="CMapMesh" or m["nodeID"] in sk: continue
    v,fs=G.mesh(m); a,b=v.min(0),v.max(0); e=b-a
    if a[2]>110 and e[0]*e[1]>30000 and b[2]<500 or m["nodeID"]==109: p,q=px(b[0],a[1]),px(a[0],b[1]); d.rectangle((*p,*q),outline=(60,255,120),width=4)
O,B,R=(255,150,0),(70,170,255),(255,60,60)
def box(r,c,w=6): d.rectangle(r,outline=c,width=w)
def arrow(a,b,c):
    d.line((*a,*b),fill=c,width=8); v=np.array(b,float)-a; v/=np.linalg.norm(v); n=np.array((-v[1],v[0])); d.polygon([tuple(b+v*10),tuple(np.array(b)-v*18+n*15),tuple(np.array(b)-v*18-n*15)],fill=c)
def pin(n,x,y,c): d.ellipse((x-27,y-27,x+27,y+27),fill=c,outline="white",width=4); w=d.textlength(str(n),font=F(34)); d.text((x-w/2,y-20),str(n),font=F(34),fill="white")
# wrong place: where the map has it (orange) and where it goes
for r,t in(((1293,1751,1564,1850),(1241,1722,1523,1822)),((849,1751,1120,1850),(826,1722,1108,1820)),((693,510,846,634),(665,477,815,600))):
    box(r,O); arrow(((r[0]+r[2])/2,(r[1]+r[3])/2),((t[0]+t[2])/2-14,(t[1]+t[3])/2-16),O)
for k in(1300,1370,1440): d.ellipse((1281-35,k-35,1281+35,k+35),outline=O,width=6)
box((188,1835,1115,2205),O); box((1218,1968,1418,2088),B); box((1212,2100,1365,2206),B)
for r in((378,1405,463,1735),(246,1000,362,1178),(258,1306,394,1376),(464,1237,552,1306),(378,505,594,602),(275,557,384,648),(1304,360,1402,598),(1552,800,1656,1065),(1563,1410,1732,1540)): box(r,B)
for n,x,y,c in((1,1490,1715,O),(2,960,1715,O),(3,640,2020,O),(4,1340,1370,O),(5,652,470,O),(6,1318,1960,B),(7,1290,2215,B),(8,420,1570,B),(9,304,1090,B),(10,486,500,B),(11,1353,350,B),(12,1604,790,B),(13,1650,1550,B)): pin(n,x,y,c)
C=I.crop((150,130,1830,2330)); w,h=C.size; P=Image.new("RGB",(w+820,h),(250,250,247)); P.paste(C,(0,0)); t=ImageDraw.Draw(P); y=34
t.text((w+36,y),"Your map over the 2024 aerial photo",font=F(38),fill=(20,20,20)); y+=62; t.text((w+36,y),"North is up, so this is your map turned upside down",font=F(27,0),fill=(90,90,90)); y+=64
for c,x in(((40,190,90),"Already in the right place"),(O,"In the map, but needs moving"),((40,130,230),"Missing from the map")): t.rectangle((w+38,y+3,w+68,y+33),fill=c); t.text((w+84,y),x,font=F(30,0),fill=(30,30,30)); y+=48
y+=26
for n,c,a,b in((1,O,"Classroom block by the hall","4.8 m west, 2.8 m towards the yard"),(2,O,"Classroom block by the courts","2 m west, 3 m towards the yard"),(3,O,"Courts","Further west, over twice as wide"),(4,O,"Umbrellas","Closer together, about 7 m apart"),(5,O,"Furnished building at H11","3 m west, 3 m north"),(6,B,"Playground",""),(7,B,"Practice nets or cage",""),(8,B,"Long classroom block",""),(9,B,"Large white building",""),(10,B,"Two small classroom blocks",""),(11,B,"Building beside the car park",""),(12,B,"Buildings along the field edge","Partly in your map as walls"),(13,B,"South end of the gym annex","About 4 m longer than yours")):
    t.ellipse((w+36,y,w+84,y+48),fill=c); q=t.textlength(str(n),font=F(28)); t.text((w+60-q/2,y+8),str(n),font=F(28),fill="white"); t.text((w+102,y-2),a,font=F(31),fill=(20,20,20)); t.text((w+102,y+36),b,font=F(26,0),fill=(90,90,90)); y+=88 if b else 70
P.save("../reference/aerial/findings.png"); P.resize((P.width*2//3,P.height*2//3),Image.LANCZOS).save(sys.argv[1]+"/fs.png")
print("courts",mp(188,1835),mp(1115,2205)); print("playground",mp(1218,1968),mp(1418,2088)); print("nets",mp(1212,2100),mp(1365,2206)); print("umbrellas",[mp(1281,k) for k in(1300,1370,1440)]); print("units per metre",s*10.45,"=",round(s*10.45/39.37,3),"x real inches")
