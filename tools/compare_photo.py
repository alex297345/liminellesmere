"""Put the map beside Street View photos, from the same spot and angle.   python compare_photo.py ../reference/views/street.json out.png
   view = {"name","photo": file in reference/streetview, "at":[x,y,z], "heading": compass degrees (map +y is south), "fov": vertical degrees}"""
import json, math, os, subprocess, sys, tempfile; from PIL import Image, ImageDraw, ImageFont; from paths import *
V=json.load(open(sys.argv[1])); T=tempfile.mkdtemp().replace("\\","/"); W,H=1568,744; top,bot=176,626; w=1000; h=round(w*(bot-top)/W)
for v in V: a=math.radians(v["heading"]); v["look"]=[v["at"][0]-1000*math.sin(a),v["at"][1]-1000*math.cos(a),v["at"][2]]
json.dump(V,open(T+"/v.json","w")); r=subprocess.run([BLENDER,"-b","-P",f"{ROOT}/tools/preview.py","--",f"{CS_CONTENT}/maps/the_school.vmap",T+"/v.json",T],capture_output=True,text=True,errors="replace",env={**os.environ,"PREVIEW_SIZE":f"{W},{H}"})
f=ImageFont.truetype("arialbd.ttf",22); O=Image.new("RGB",(w,len(V)*(2*h+22)),(250,250,247)); d=ImageDraw.Draw(O)
for i,v in enumerate(V):
    for j,(p,l) in enumerate(((f"{ROOT}/reference/streetview/{v['photo']}.jpg","Street View, July 2023"),(f"{T}/{v['name']}.png","New map"))): y=i*(2*h+22)+j*(h+4); O.paste(Image.open(p).convert("RGB").crop((0,top,W,bot)).resize((w,h),Image.LANCZOS),(0,y)); d.text((8,y+5),l,font=f,fill="yellow",stroke_width=2,stroke_fill="black")
O.save(sys.argv[2]); print("saved",sys.argv[2])
