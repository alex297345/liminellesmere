import glob,sys; from PIL import Image,ImageDraw
f=sorted(glob.glob("../reference/cs2_2026-12-14/[0-9]*.png")); print(len(f))
for k in range(0,len(f),9):
    s=Image.new("RGB",(1920,1080))
    for i,p in enumerate(f[k:k+9]):
        m=Image.open(p).convert("RGB").resize((640,360),Image.LANCZOS); ImageDraw.Draw(m).text((8,342),p[-40:].replace("\\","/").split("/")[-1],fill="red"); s.paste(m,(i%3*640,i//3*360))
    s.save(sys.argv[1]+f"/contact{k//9}.png")
