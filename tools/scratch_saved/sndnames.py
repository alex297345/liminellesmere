import re,sys,lz4.block,zstandard; from srctools.vpk import VPK
G="E:/SteamLibrary/steamapps/common/Counter-Strike Global Offensive/game/"; v=VPK(G+"csgo/pak01_dir.vpk")
def names(x):
    b=v[x].read(); out=b""
    for m in re.finditer(rb"VK|KV",b):
        i=m.start()
        for off in range(i,min(len(b),i+200)):
            try: o=lz4.block.decompress(b[off:],uncompressed_size=1<<20); out+=o if len(o)>200 else b""
            except Exception: pass
    for m in re.finditer(re.escape(b"\x28\xb5\x2f\xfd"),b):
        try: out+=zstandard.ZstdDecompressor().decompressobj().decompress(b[m.start():])
        except Exception: pass
    return [(m.start(),b[m.start()-2:m.start()+6]) for m in re.finditer(rb"VK|KV",b)][:6],sorted(set(m.decode() for m in re.findall(rb"[A-Za-z][A-Za-z0-9_]*\.[A-Za-z0-9_.]{3,60}",out) if not re.search(rb"\.(vsnd|wav|mp3)$",m)))
for x in sys.argv[1:]:
    h,n=names("soundevents/ambience/game_sounds_%s.vsndevts_c"%x); print("==",x,h,len(n)); print(n[:150])
