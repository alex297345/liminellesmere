"""Side-by-side sheets: Street View (left) and the map in CS2 (right), per spot, 4 headings a sheet.   python street_pairs.py  -> reference/street8_pairs/"""
import os; from PIL import Image, ImageDraw, ImageFont; from paths import *
N={0:"north",45:"north-east",90:"east",135:"south-east",180:"south (the school)",225:"south-west",270:"west",315:"north-west"}
o=f"{ROOT}/reference/street8_pairs"; os.makedirs(o,exist_ok=True); f=ImageFont.truetype("arialbd.ttf",20); w,h=780,347
for k in "ABCD":
    for part in (0,1):
        S=Image.new("RGB",(2*w+6,4*(h+6)),(250,250,247)); d=ImageDraw.Draw(S)
        for r in range(4):
            a=(part*4+r)*45
            for j,p in enumerate((f"{ROOT}/reference/streetview8/{k}_{a:03d}.jpg",f"{ROOT}/reference/cs2_street8/{k}_{a:03d}.png")):
                S.paste(Image.open(p).convert("RGB").resize((w,h),Image.LANCZOS),(j*(w+6),r*(h+6))); d.text((j*(w+6)+8,r*(h+6)+h-28),(f"Spot {k}, looking {N[a]}: Street View July 2023" if j==0 else "the map (CS2)"),font=f,fill="yellow",stroke_width=2,stroke_fill="black")
        S.save(f"{o}/{k}{part+1}.jpg",quality=88); print(k,part)
