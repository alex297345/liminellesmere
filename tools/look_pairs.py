"""Look trial sheets: Street View | the map before | the map with the trial look, for chosen views.   python look_pairs.py [afterdir]  -> reference/look_trial/"""
import os, sys; from PIL import Image, ImageDraw, ImageFont; from paths import *
aft=sys.argv[1] if len(sys.argv)>1 else f"{ROOT}/reference/cs2_street8_look"; o=f"{ROOT}/reference/look_trial"; os.makedirs(o,exist_ok=True); f=ImageFont.truetype("arialbd.ttf",18); w,h=640,285
SETS={"street_1":["A_180","B_180","C_180","D_180"],"street_2":["C_270","D_090","B_000","A_045"],"street_3":["A_135","B_225","C_135","D_225"]}
for name,views in SETS.items():
    S=Image.new("RGB",(3*w+12,len(views)*(h+6)),(250,250,247)); d=ImageDraw.Draw(S)
    for r,v in enumerate(views):
        for j,(p,t) in enumerate(((f"{ROOT}/reference/streetview8/{v}.jpg","Street View July 2023"),(f"{ROOT}/reference/cs2_street8/{v}.png","the map before"),(f"{aft}/{v}.png","the map with the trial look"))):
            S.paste(Image.open(p).convert("RGB").resize((w,h),Image.LANCZOS),(j*(w+6),r*(h+6))); d.text((j*(w+6)+8,r*(h+6)+h-26),f"{v[0]}: {t}",font=f,fill="yellow",stroke_width=2,stroke_fill="black")
    S.save(f"{o}/{name}.jpg",quality=88); print(name)
xs=sorted(x for x in os.listdir(aft) if x.startswith("x_"))
if xs:
    S=Image.new("RGB",(3*w+12,((len(xs)+2)//3)*(h+6)),(250,250,247)); d=ImageDraw.Draw(S)
    for i,x in enumerate(xs): S.paste(Image.open(f"{aft}/{x}").convert("RGB").resize((w,h),Image.LANCZOS),((i%3)*(w+6),(i//3)*(h+6))); d.text(((i%3)*(w+6)+8,(i//3)*(h+6)+h-26),x[2:-4].replace("_"," "),font=f,fill="yellow",stroke_width=2,stroke_fill="black")
    S.save(f"{o}/closeups.jpg",quality=88); print("closeups")
