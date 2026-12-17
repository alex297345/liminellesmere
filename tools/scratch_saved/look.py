"""python look.py views.json out.jpg [photo ...]: render the views of the_school.vmap; a photo beside each if given"""
import json,os,subprocess,sys,tempfile; sys.path.insert(0,"."); from PIL import Image; from paths import *
V=json.load(open(sys.argv[1])); T=tempfile.mkdtemp().replace("\\","/")
r=subprocess.run([BLENDER,"-b","-P",f"{ROOT}/tools/preview.py","--",os.environ.get("SCHOOL_OUT") or f"{CS_CONTENT}/maps/the_school.vmap",os.path.abspath(sys.argv[1]),T],capture_output=True,text=True,errors="replace",env={**os.environ,"PREVIEW_SIZE":os.environ.get("PREVIEW_SIZE","900,700")})
ims=[Image.open(f"{T}/{v['name']}.png").convert("RGB") if os.path.exists(f"{T}/{v['name']}.png") else None for v in V]
if None in ims: print(r.stdout[-1500:],r.stderr[-800:])
ims=[i for i in ims if i]; w,h=ims[0].size; c=2; o=Image.new("RGB",(c*w,((len(ims)+1)//c)*h)); [o.paste(i,(k%c*w,k//c*h)) for k,i in enumerate(ims)]; o.save(sys.argv[2],quality=90); print("saved",o.size)
