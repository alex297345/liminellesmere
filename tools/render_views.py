import sys,json,subprocess,os; from PIL import Image; sys.path.insert(0,"C:/Users/alex2/tf2-mapping/tools"); from paths import *
vj,out=sys.argv[1:3]; T=out+"_d"; os.makedirs(T,exist_ok=True); subprocess.run([BLENDER,"-b","-P",f"{ROOT}/tools/preview.py","--",f"{CS_CONTENT}/maps/the_school.vmap",vj,T],capture_output=True)
V=json.load(open(vj)); O=Image.new("RGB",(len(V)*484,768)); [O.paste(Image.open(f"{T}/{v['name']}.png").convert("RGB"),(i*484,0)) for i,v in enumerate(V)]; O.save(out+".png")
