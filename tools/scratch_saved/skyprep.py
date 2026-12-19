"""the downloaded sky with the sun's disc clamped (the map's own sun light does the sunshine; an unclamped disc would light everything twice and bake noisily)"""
import bpy, numpy as np, sys
src,dst=sys.argv[-2:]; im=bpy.data.images.load(src); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)
L=a[...,:3]@np.array([.2126,.7152,.0722],np.float32); k=np.minimum(1,float(__import__("os").environ.get("SKYCLAMP","4"))/np.maximum(L,1e-6)); a[...,:3]*=k[...,None]; a[...,3]=1
o=bpy.data.images.new("o",w,h,float_buffer=True,alpha=False); o.pixels.foreach_set(a.ravel()); o.filepath_raw=dst; o.file_format="OPEN_EXR"; 
s=bpy.context.scene.render.image_settings; s.file_format="OPEN_EXR"; s.color_depth="16"; s.exr_codec="ZIP"; s.color_mode="RGB"; o.save_render(dst,scene=bpy.context.scene); print("SAVED",dst)
