"""Looks things up in TF2's content: shared custom folder first, then the VPKs."""
import os, struct, re, functools; from srctools.vpk import VPK; from paths import *
@functools.lru_cache(None)
def vpks(): return [VPK(f"{TF}/{p}") for p in("tf/tf2_misc_dir.vpk","tf/tf2_textures_dir.vpk","hl2/hl2_misc_dir.vpk","hl2/hl2_textures_dir.vpk")]
def read(path):
    p=f"{TF_CUSTOM}/{path}"
    if os.path.exists(p): return open(p,"rb").read()
    for v in vpks():
        if path.lower() in v: return v[path.lower()].read()
@functools.lru_cache(None)
def texsize(mat):
    d=read(f"materials/{mat.lower()}.vmt")
    if d is None: return None
    m=re.search(r'"?\$basetexture"?\s+"?([^"\s]+)',d.decode("latin1"),re.I); t=read("materials/%s.vtf"%m.group(1).lower().replace("\\","/")) if m else None
    return struct.unpack_from("<HH",t,16) if t else (512,512)
@functools.lru_cache(None)
def model(m):
    """-> (min, max, usable as prop_static) or None"""
    d=read(m)
    if d is None: return None
    f=struct.unpack_from("<6f",d,104); return f[:3],f[3:],bool(struct.unpack_from("<i",d,152)[0]&0x10)
