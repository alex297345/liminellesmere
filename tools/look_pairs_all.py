"""Whole-school before/after sheets for the look: the site's pictures (notes_page/shots, as published) | a new shots_cs2.py run.   python look_pairs_all.py newdir  -> reference/look_trial/school_N.jpg"""
import os, re, sys; from PIL import Image, ImageDraw, ImageFont; from paths import *
new=sys.argv[1]; o=f"{ROOT}/reference/look_trial"; os.makedirs(o,exist_ok=True); f=ImageFont.truetype("arialbd.ttf",18); w,h=800,450
N={int(m[1]):x for x in os.listdir(new) if (m:=re.match(r"(\d+)_",x))}
PICK=[1,2,4,7,8,12,15,16,26,27,28,29,33,9,10,13,22,31,36,41,43,47,50,58]
for s in range(0,len(PICK),6):
    S=Image.new("RGB",(2*w+6,6*(h+6)),(250,250,247)); d=ImageDraw.Draw(S)
    for r,i in enumerate(PICK[s:s+6]):
        for j,p in enumerate((f"{ROOT}/notes_page/shots/{i:02d}.jpg",f"{new}/{N.get(i,'')}")):
            if os.path.isfile(p): S.paste(Image.open(p).convert("RGB").resize((w,h),Image.LANCZOS),(j*(w+6),r*(h+6)))
            d.text((j*(w+6)+8,r*(h+6)+h-26),(N.get(i,str(i))[3:-4].replace("_"," ")+": ")+("as published" if j==0 else "with the look"),font=f,fill="yellow",stroke_width=2,stroke_fill="black")
    S.save(f"{o}/school_{s//6+1}.jpg",quality=86); print("school",s//6+1)
