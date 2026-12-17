"""Render the_school.vmap from chosen viewpoints and put each beside its video frame.
   python compare.py ../reference/views/area5.json ../reference/out.png [map name]
   view = {"name", "t": video second, "fov": vertical degrees, "at": [x,y,z], "look": [x,y,z]}. Eye height that matches the phone is about z 80."""
import json, os, subprocess, sys, tempfile; from PIL import Image, ImageDraw, ImageFont; from paths import *
vj,out=sys.argv[1:3]; name=sys.argv[3] if len(sys.argv)>3 else "the_school"; V=json.load(open(vj)); T=tempfile.mkdtemp().replace("\\","/")
r=subprocess.run([BLENDER,"-b","-P",f"{ROOT}/tools/preview.py","--",f"{CS_CONTENT}/maps/{name}.vmap",os.path.abspath(vj),T],capture_output=True,text=True,errors="replace")
if r.stdout.count("\nview ")+r.stdout.startswith("view ")<len(V): sys.exit(r.stdout[-1500:]+r.stderr[-1500:])
K=json.load(open(f"{ROOT}/reference/walk/keep.json")); f=ImageFont.truetype("arialbd.ttf",20); O=Image.new("RGB",(len(V)*390,1250),(250,250,247)); d=ImageDraw.Draw(O)
for i,v in enumerate(V):
    t=min(K,key=lambda k:abs(k-v["t"])); a=Image.open(f"{ROOT}/reference/walk/f/{t:04d}.jpg"); a=a.crop((0,0,a.width,int(a.width*1.6))).resize((384,614),Image.LANCZOS); O.paste(a,(i*390,0)); O.paste(Image.open(f"{T}/{v['name']}.png").convert("RGB").resize((384,614)),(i*390,630)); d.text((i*390+6,4),f"Video {t//60}:{t%60:02d}",font=f,fill="yellow"); d.text((i*390+6,634),"New map",font=f,fill="yellow")
O.save(out); print("saved",out)
