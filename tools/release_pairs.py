"""Full-resolution before/after pictures for a release, from the numbers the user picked on the overview sheets (reference/release_pick/pick_N.jpg).
   python release_pairs.py 13 2 7 ...   -> reference/release_shots/NNN_name.jpg, before on the left, after on the right, each 2560x1400 (the top 40 rows with the tools' FPS counter are cut off).
   Pictures come from build/rel_before (the map with LOOK=False, quality 0: what was published on 19 December) and build/rel_after (shots_release.py)."""
import os, sys; from PIL import Image, ImageDraw, ImageFont; from paths import *
o=f"{ROOT}/reference/release_shots"; os.makedirs(o,exist_ok=True); f=ImageFont.truetype("arialbd.ttf",44); N={int(x[:3]):x for x in os.listdir(f"{BUILD}/rel_after") if x[0].isdigit()}
for k in map(int,sys.argv[1:]):
    S=Image.new("RGB",(2*2560+12,1400),"white"); d=ImageDraw.Draw(S)
    for j,(q,t) in enumerate((("rel_before","Before"),("rel_after","After"))): S.paste(Image.open(f"{BUILD}/{q}/{N[k]}").convert("RGB").crop((0,40,2560,1440)),(j*2572,0)); d.text((j*2572+28,1400-78),t,font=f,fill="white",stroke_width=4,stroke_fill="black")
    S.save(f"{o}/{N[k][:-4]}.jpg",quality=92,subsampling=0); print(f"{o}/{N[k][:-4]}.jpg",os.path.getsize(f"{o}/{N[k][:-4]}.jpg")//1024,"KB")
