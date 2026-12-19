"""Which edges of the six skybox faces join: for a stock TF2 sky and for ours. Same table = ours is laid out as the engine expects.   python sky_edges.py"""
import numpy as np, glob; from PIL import Image; from srctools.vpk import VPK; from srctools.vtf import VTF; from paths import *
def edges(im):
    a=np.asarray(im.convert("RGB").resize((256,256)),float); return {"T":a[0],"B":a[-1],"L":a[:,0],"R":a[:,-1]}
def table(F):
    E={k:edges(v) for k,v in F.items()}; out={}
    for a in F:
        for ea in "TLR":
            best=min(((np.abs(E[a][ea]-(E[b][eb][::-1] if fl else E[b][eb])).mean(),b,eb,fl) for b in F if b!=a for eb in "TBLR" for fl in(0,1)),key=lambda q:q[0]); out[a+ea]=(best[1]+best[2]+("~" if best[3] else ""),round(best[0],1))
    return out
import io
v=None
for p in glob.glob(f"{TF}/tf/tf2_textures_dir.vpk"): v=VPK(p)
stock={}
for f in("rt","bk","lf","ft","up"):
    t=VTF.read(io.BytesIO(v[f"materials/skybox/sky_tf2_04{f}.vtf"].read())); t.load(); fr=t.get(); stock[f]=Image.frombytes("RGBA",(fr.width,fr.height),bytes(fr))
ours={f:Image.open(f"{BUILD}/ph/tf2sky/{f}.png") for f in("rt","bk","lf","ft","up")}
a,b=table(stock),table(ours)
for k in a: print(k,"stock",a[k],"ours",b[k],"" if a[k][0]==b[k][0] else "  <-- differs")
