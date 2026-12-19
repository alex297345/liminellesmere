import re,zstandard,sys; from srctools.vpk import VPK
G="E:/SteamLibrary/steamapps/common/Counter-Strike Global Offensive/game/"; s=VPK(G+"csgo/shaders_pc_dir.vpk")
names=[f.filename for f in s]; print(sorted({re.sub(r"_pc_.*","",n.split("/")[-1]) for n in names if "features" in n}))
def feats(n):
    d=s[f"shaders/vfx/{n}_pc_50_features.vcs"].read(); out=b""
    for m in re.finditer(re.escape(b"\x28\xb5\x2f\xfd"),d):
        try: out+=zstandard.ZstdDecompressor().decompressobj().decompress(d[m.start():])
        except Exception: pass
    return out
for n in sys.argv[1:]:
    out=feats(n); S=sorted(set(x.decode() for x in re.findall(rb"[A-Za-z_][A-Za-z0-9_ ]{3,60}",out))); print("=====",n); print([x for x in S if x.startswith(("F_","Texture","g_fl","g_v","g_b","g_n"))][:170])
v=VPK(G+"csgo/pak01_dir.vpk"); N=[f.filename for f in v]
print("VPOST",[x for x in N if x.endswith(".vpost_c")][40:120])
print("WATER",[x for x in N if "water" in x and x.endswith(".vmat_c")][:40])
print("PART",[x for x in N if x.endswith(".vpcf_c") and re.search(r"leaf|leaves|dust_mote|motes|pollen|insect|bird|fly",x)][:50])
print("SNDEV",[x for x in N if x.endswith(".vsndevts_c")][:40])
print("SCAPE",[x for x in N if "soundscape" in x][:30])
