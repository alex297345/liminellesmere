"""The photographic look (user, 2026-12-19: "keep this look and extend it"; ideas: docs/photoreal_todo.md). ONE switch for all of it: LOOK.
Scanned real surfaces (fetch_scanned.py -> shared/textures/scan_*, CC0) stand in for the generated textures when build_textures.py builds them, for CS2 and TF2 alike:
  "swap":   the scan replaces the texture outright (ground: nothing about the school is lost).
  "detail": the school's own colour and pattern stay (they were matched to the video); the scan only adds real unevenness: its light and dark, its bumps, its roughness. Strength 0..1.
The scan_* folders are sources only and are not built as materials themselves."""
import os, json, numpy as np; from PIL import Image; from paths import *
LOOK=True
SCAN={"asphalt":("scan_asphalt","swap",1),"asphalt_patch":("scan_asphalt_new","swap",1),"grass_lawn":("scan_lawn","swap",1),"grass_rough":("scan_paddock","swap",1),"gravel":("scan_gravel","swap",1),"dirt":("scan_dirt","swap",1),
      "corrugated_dark":("scan_iron_dark","swap",1),"concrete_agg":("scan_concrete","swap",1),"woodchip":("scan_woodchip","swap",1)}
for donor,s,names in(("scan_paint",.55,"cream_panel cream_ribbed white_paint painted_red door_white green_paint paint_darkgreen paint_panelgreen paint_schoolblue paint_seatgreen siding"),("scan_paint",.3,"ceiling_white"),
                     ("scan_grime",.6,"roof_yellow roof_red roof_slate corrugated_grey galvanised"),("scan_wood",.5,"wood_orange timber_grey timber_brown timber_green deck_grey deck_across planks ply_honey wood_beam boards_diagonal boards_weathered laminate_brown"),
                     ("scan_carpet",.35,"carpet_charcoal carpet_brown"),("scan_concrete",.5,"paving_dark concrete_block brick_paver stone"),("scan_concrete",.3,"lino_grey lino_terracotta")):
    for n in names.split(): SCAN[n]=(donor,"detail",s)
def resolve(n,d):
    """the folder build_textures.py should read texture n from: its own, or a processed copy in build/look_tex"""
    if not LOOK or n not in SCAN: return d
    donor,mode,s=SCAN[n]; D=f"{TEX}/{donor}"; o=f"{BUILD}/look_tex/{n}"; os.makedirs(o,exist_ok=True)
    src=[f"{d}/{k}.png" for k in("color","normal","rough")]+[f"{D}/{k}.png" for k in("color","normal","rough","ao")]+[__file__]
    if os.path.exists(o+"/color.png") and os.path.getmtime(o+"/color.png")>max(os.path.getmtime(f) for f in src if os.path.exists(f)): return o
    for f in("texture.json","alpha.png"):
        if os.path.exists(f"{d}/{f}"): Image.open(f"{d}/{f}").save(f"{o}/{f}") if f.endswith("png") else open(f"{o}/{f}","w").write(open(f"{d}/{f}").read())
    if mode=="swap":
        for k in("color","normal","rough","ao"):
            if os.path.exists(f"{D}/{k}.png"): Image.open(f"{D}/{k}.png").save(f"{o}/{k}.png")
        return o
    g=Image.open(d+"/color.png").convert("RGB"); sz=g.size; ld=lambda f,m:np.asarray(Image.open(f).convert(m).resize(sz,Image.LANCZOS),float)/255
    L=ld(D+"/color.png","L"); r=np.clip(L/L.mean(),.6,1.5); c=np.asarray(g,float)/255*(1+s*(r-1))[...,None]; Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(o+"/color.png")
    n1=(ld(d+"/normal.png","RGB") if os.path.exists(d+"/normal.png") else np.broadcast_to(np.array((.5,.5,1.)),(sz[1],sz[0],3)))*2-1; n2=ld(D+"/normal.png","RGB")*2-1; v=np.dstack([n1[...,0]+s*n2[...,0],n1[...,1]+s*n2[...,1],np.maximum(n1[...,2],.05)]); v/=np.linalg.norm(v,axis=2,keepdims=True)
    Image.fromarray(((v/2+.5)*255).astype(np.uint8)).save(o+"/normal.png")
    r1=ld(d+"/rough.png","L") if os.path.exists(d+"/rough.png") else np.full((sz[1],sz[0]),.8); r2=ld(D+"/rough.png","L"); Image.fromarray((np.clip(r1+s*(r2-r2.mean()),0,1)*255).astype(np.uint8)).save(o+"/rough.png")
    if os.path.exists(D+"/ao.png"): a=ld(D+"/ao.png","L"); Image.fromarray((np.clip(1-s*(1-a),0,1)*255).astype(np.uint8)).save(o+"/ao.png")
    return o
