"""plan.py in.vmf out.png : top-down plan cut at 110u above ground so rooms show, with a letter/number grid"""
import sys; from walk import *; from PIL import Image, ImageDraw, ImageFont
vmf,B=brushes(sys.argv[1]); B=[b for b in B if 6 not in b[4].visgroup_ids]; lo,hi=(-3600,-6000,-16),(5600,3600,110); g=Grid(B,lo,hi)
h=np.where(g.S.any(2),g.n[2]-np.argmax(g.S[:,:,::-1],2),0)*8-16
im=np.full((*g.n[:2],3),(214,226,205),np.uint8)
for a,c in((2,(226,226,214)),(26,(236,220,190)),(40,(196,170,130)),(64,(150,130,110)),(96,(60,62,70))): im[h>=a]=c
I=Image.fromarray(im.transpose(1,0,2)[::-1]); d=ImageDraw.Draw(I); f=ImageFont.truetype("arialbd.ttf",30); s=ImageFont.truetype("arial.ttf",17)
P=lambda x,y:((x-lo[0])/8,(hi[1]-y)/8); n=0
for i,x in enumerate(range(lo[0],hi[0],800)):
    d.line((*P(x,hi[1]),*P(x,lo[1])),fill=(90,120,200))
    for j,y in enumerate(range(hi[1],lo[1],-800)):
        if i==0: d.line((*P(lo[0],y),*P(hi[0],y)),fill=(90,120,200))
        X,Y=P(x,y); d.text((X+4,Y+2),"ABCDEFGHIJKLMNOP"[i]+str(j+1),font=s,fill=(30,60,170))
for e in vmf.entities:
    if e["classname"]=="prop_static":
        x,y,z=map(float,e["origin"].split()); X,Y=P(x,y); r,c=((9,(70,140,70)) if "tree" in e["model"] else (3,(90,160,80)) if "shrub" in e["model"] else (4,(170,80,30))); d.ellipse((X-r,Y-r,X+r,Y+r),fill=c)
    if e["classname"]=="info_target": X,Y=P(*map(float,e["origin"].split()[:2])); d.text((X-60,Y-16),e["targetname"].replace("bombsite_","Site "),font=f,fill=(200,30,30))
I.save(sys.argv[2]); print(I.size)
