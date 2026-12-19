import bpy, numpy as np, sys
im=bpy.data.images.load(sys.argv[-1]); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]   # row 0 = top
L=a@np.array([.2126,.7152,.0722]); y,x=np.unravel_index(L.argmax(),L.shape); print("SIZE",w,h,"MAX",L.max(),"at x,y",x,y,"azimuth frac",x/w,"elevation deg",90-180*y/h)
print("mean upper",a[:h//2].reshape(-1,3).mean(0),"horizon band",a[int(h*.46):int(h*.5)].reshape(-1,3).mean(0),"lower",a[h//2:].reshape(-1,3).mean(0))
for t in(1,4,16,64,256,1024): print("pixels >",t,int((L>t).sum()))
s=a[::8,::8]; s=np.clip(s/(1+s)*1.3,0,1)**(1/2.2); o=bpy.data.images.new("p",s.shape[1],s.shape[0]); b=np.ones((s.shape[0],s.shape[1],4),np.float32); b[...,:3]=s[::-1]; o.pixels.foreach_set(b.ravel()); o.filepath_raw=sys.argv[-1][:-4]+"_small.png"; o.file_format="PNG"; o.save()
