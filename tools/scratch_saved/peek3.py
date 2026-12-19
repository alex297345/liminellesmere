import re,zstandard,sys; from srctools.vpk import VPK
G="E:/SteamLibrary/steamapps/common/Counter-Strike Global Offensive/game/"; s=VPK(G+"csgo/shaders_pc_dir.vpk")
d=s["shaders/vfx/csgo_foliage_pc_50_features.vcs"].read(); out=b""
for m in re.finditer(re.escape(b"\x28\xb5\x2f\xfd"),d):
    try: out+=zstandard.ZstdDecompressor().decompressobj().decompress(d[m.start():])
    except Exception: pass
i=out.find(b"F_FOLIAGE_ANIMATION"); print(out[i-300:i+500])
v=VPK(G+"csgo/pak01_dir.vpk"); N=[f.filename for f in v]
fol=[x for x in N if x.endswith(".vmat_c") and re.search(r"overpass.*(tree|leaf|leaves|foliage|bush|ivy)",x)][:6]; print(fol)
def kv3strings(b):
    out=b""
    for m in re.finditer(re.escape(b"\x28\xb5\x2f\xfd"),b):
        try: out+=zstandard.ZstdDecompressor().decompressobj().decompress(b[m.start():])
        except Exception: pass
    return out or b
for x in fol[:2]:
    b=v[x].read(); print("==",x,[m.decode() for m in re.findall(rb"[A-Za-z_/][A-Za-z0-9_ ./-]{3,80}",b) if m.startswith((b"F_",b"g_fl",b"g_b",b"csgo",b"Texture"))][:60])
for x in("soundevents/ambience/game_sounds_overpass.vsndevts_c","soundevents/ambience/game_sounds_amb_common.vsndevts_c","soundevents/ambience/game_sounds_italy.vsndevts_c"):
    b=v[x].read(); t=kv3strings(b); print("==",x,len(b),len(t)); print(sorted(set(m.decode() for m in re.findall(rb"[A-Za-z][A-Za-z0-9_]*\.[A-Za-z0-9_.]{3,50}",t) if not m.endswith((b".vsnd",b".wav"))))[:80])
