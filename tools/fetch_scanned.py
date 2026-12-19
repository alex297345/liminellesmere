"""Scanned real materials and a photographed sky for the look trial (docs/photoreal_todo.md). All CC0 (no credit needed): Poly Haven (polyhaven.com) and ambientCG (ambientcg.com).
Downloads into build/ph/raw (kept, so a re-run does not download again) and writes shared/textures/scan_*/{color,normal,rough,ao}.png + texture.json.   python fetch_scanned.py"""
import io, json, os, urllib.request, zipfile; from PIL import Image; from paths import *
RAW=f"{BUILD}/ph/raw"; os.makedirs(RAW,exist_ok=True); UA={"User-Agent":"map-asset-fetcher/1.0"}
def get(url,name):
    p=f"{RAW}/{name}"
    if not os.path.exists(p) or os.path.getsize(p)<1000: open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=300).read()); print("  downloaded",name,os.path.getsize(p)//1024,"KB")
    return p
#        our name            source, id                 surface (TF2, CS2)       colour gain (r,g,b)
MATS={"scan_asphalt":     ("ph","asphalt_04",           "Concrete","concrete",   (.62,.62,.63)),
      "scan_asphalt_new": ("ph","clean_asphalt",        "Concrete","concrete",   (1,1,1)),
      "scan_concrete":    ("ph","concrete_floor_worn_001","Concrete","concrete",(1.18,1.2,1.2)),
      "scan_gravel":      ("ph","gravel_floor_02",      "Gravel","gravel",       (.8,.8,.8)),
      "scan_dirt":        ("ph","dirt",                 "Dirt","dirt",           (.95,.98,1.12)),
      "scan_iron_dark":   ("ph","corrugated_iron_03",   "Metal","metal",         (.64,.62,.64)),
      "scan_woodchip":    ("ph","wood_chips",           "Dirt","dirt",           (1.15,1.3,1.9)),
      "scan_paint":       ("ph","painted_plaster_wall", "Concrete","concrete",   (1,1,1)),      # the next four only lend their unevenness to the school's own textures (look.py, "detail")
      "scan_grime":       ("ph","white_plaster_02",     "Concrete","concrete",   (1,1,1)),
      "scan_wood":        ("ph","plywood",              "Wood","wood",           (1,1,1)),
      "scan_carpet":      ("ph","dirty_carpet",         "Carpet","carpet",       (1,1,1)),
      "scan_lawn":        ("acg","Grass001",            "Grass","grass",         (1,1,1)),
      "scan_paddock":     ("acg","Grass004",            "Grass","grass",         (.8,.8,.78))}
SKY="kloofendal_38d_partly_cloudy_puresky"
def ph(i):
    f=json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{i}",headers=UA),timeout=60)); o={}
    for k,src in(("color","Diffuse"),("normal","nor_gl"),("rough","Rough"),("ao","AO")):
        if src in f: o[k]=Image.open(get(f[src]["1k"]["png"]["url"],f"{i}_{k}.png"))
    return o
def acg(i):
    z=zipfile.ZipFile(get(f"https://ambientcg.com/get?file={i}_1K-PNG.zip",f"{i}.zip")); o={}
    for k,src in(("color","_Color"),("normal","_NormalGL"),("rough","_Roughness"),("ao","_AmbientOcclusion")):
        n=[q for q in z.namelist() if src+"." in q]
        if n: o[k]=Image.open(io.BytesIO(z.read(n[0])))
    return o
if __name__=="__main__":
    for n,(src,i,ts,cs,gain) in MATS.items():
        o=(ph if src=="ph" else acg)(i); d=f"{TEX}/{n}"; os.makedirs(d,exist_ok=True)
        for k,im in o.items():
            im=im.convert("RGB" if k in("color","normal") else "L").resize((1024,1024),Image.LANCZOS)
            if k=="color" and gain!=(1,1,1): im=Image.merge("RGB",[c.point(lambda v,g=g:min(255,int(v*g))) for c,g in zip(im.split(),gain)])
            im.save(f"{d}/{k}.png")
        json.dump(dict(tf2_surfaceprop=ts,cs2_surfaceprop=cs,source=f"{'Poly Haven' if src=='ph' else 'ambientCG'} {i} (CC0)"),open(d+"/texture.json","w"),indent=1); print("made",n,"from",i,sorted(o))
    f=json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{SKY}",headers=UA),timeout=60)); print("sky:",get(f["hdri"]["4k"]["exr"]["url"],SKY+"_4k.exr"))
