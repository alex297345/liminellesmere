"""frames.py video outdir : crops the phone picture out of the call recording, keeps the sharpest frame per 7s, skips freezes"""
import subprocess, sys, os, json, numpy as np; from PIL import Image, ImageDraw, ImageFont
V,O=sys.argv[1:3]; os.makedirs(O+"/f",exist_ok=True); W,H,F=1280,720,3; p=subprocess.Popen(["ffmpeg","-v","error","-i",V,"-vf",f"fps={F}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE); best=None; last=None; keep=[]; skip=0; i=0; win=7*F; crop=None
def box(a):
    g=a.max(2).astype(int); band=g[110:540]; on=(band>26).mean(0)>.25
    for cx in(640,740):
        if on[cx-10:cx+10].mean()<.5: continue
        l=r=cx
        while l>0 and on[max(l-6,0):l].any(): l-=1
        while r<W-1 and on[r+1:r+7].any(): r+=1
        if 230<=r-l<=420:
            col=(g[:,l+10:r-10]>26).mean(1)>.2; t=b=320
            while t>22 and col[max(t-8,0):t].any(): t-=1
            while b<H-1 and col[b+1:b+9].any(): b+=1
            h=(r-l)*16/9
            if abs((b-t)-h)<90: return l,t,r,b
def flush():
    global best,last,skip
    if best:
        s,t,im=best; sm=np.asarray(im.convert("L").resize((36,64)),float)
        if last is None or np.abs(sm-last).mean()>3.5: im.save(f"{O}/f/{int(t):04d}.jpg",quality=93); keep.append(int(t)); last=sm
        else: skip+=1
    best=None
while True:
    d=p.stdout.read(W*H*3)
    if len(d)<W*H*3: break
    a=np.frombuffer(d,np.uint8).reshape(H,W,3); b=box(a); t=i/F
    if b: crop=b
    if b:
        im=Image.fromarray(a[b[1]:b[3],b[0]:b[2]]); g=np.asarray(im.convert("L").resize((270,480)),float); s=np.abs(np.diff(g,2,0)).mean()+np.abs(np.diff(g,2,1)).mean()
        if best is None or s>best[0]: best=(s,t,im)
    i+=1
    if i%win==0: flush()
flush(); print("kept",len(keep),"frozen/duplicate windows",skip); f=ImageFont.truetype("arialbd.ttf",20); n=0
for k in range(0,len(keep),24):
    S=Image.new("RGB",(8*240,3*427))
    for j,t in enumerate(keep[k:k+24]):
        im=Image.open(f"{O}/f/{t:04d}.jpg").resize((240,427)); dr=ImageDraw.Draw(im); dr.rectangle((0,0,62,24),fill=(0,0,0)); dr.text((4,1),"%d:%02d"%(t//60,t%60),font=f,fill=(255,230,0)); S.paste(im,((j%8)*240,(j//8)*427))
    n+=1; S.save(f"{O}/s{n:02d}.jpg",quality=88)
print("sheets",n); json.dump(keep,open(O+"/keep.json","w"))
