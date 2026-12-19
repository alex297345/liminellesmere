"""The photographed sky as six TF2 skybox faces (Blender, for reading the .exr).  blender -b -P sky_tf2.py -- sky.exr outdir
World direction -> picture: the sun (u 0.599 in the picture) is put where the map's sun stands (from the south-west corner of the axes: azimuth 225 degrees), as in CS2.
Faces as the engine reads them: rt +X, lf -X, bk +Y, ft -Y, up, dn; s to the right, t up."""
import bpy, numpy as np, sys, os
src,out=sys.argv[-2:]; os.makedirs(out,exist_ok=True); im=bpy.data.images.load(src); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]
N=1024; s,t=np.meshgrid(np.linspace(-1,1,N),np.linspace(1,-1,N)); one=np.ones_like(s)
F={"rt":(one,-s,t),"lf":(-one,s,t),"bk":(s,one,t),"ft":(-s,-one,t),"up":(-t,-s,one),"dn":(t,-s,-one)}       # the engine draws its axes in the order rt, lf, bk, ft (skytexorder 0,2,1,3): with bk and lf the other way round the faces did not join (seen in TF2, 2026-12-19)
for k,(x,y,z) in F.items():
    az=np.degrees(np.arctan2(y,x)); el=np.degrees(np.arctan2(z,np.hypot(x,y))); u=(0.599-(az-225)/360)%1; v=.5-el/180
    c=a[np.clip((v*h).astype(int),0,h-1),(u*w).astype(int)%w]; c=np.clip(c/(1+c)*1.5,0,1)**(1/2.2)
    o=bpy.data.images.new(k,N,N); b=np.ones((N,N,4),np.float32); b[...,:3]=c[::-1]; o.pixels.foreach_set(b.ravel()); o.filepath_raw=f"{out}/{k}.png"; o.file_format="PNG"; o.save(); print("FACE",k)
