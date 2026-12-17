"""python release_cs2.py [out.vpk]   one file with the whole CS2 map for friends -> release/cs2/the_school.vpk (goes in game/csgo/maps, then "map the_school" in the console).
The built map only points at our own materials and models, which lie loose in the addon folder of this PC. This follows every reference, adds those files and the radar, and stops if something is found nowhere."""
import hashlib, os, re, struct, sys, zlib; from paths import *; from srctools.vpk import VPK
N="the_school"; out=sys.argv[1] if len(sys.argv)>1 else f"{ROOT}/release/cs2/{N}.vpk"; os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True)
src={f.filename:f for f in VPK(f"{CS_GAME}/maps/{N}.vpk")}; valve=set()
for p in ("csgo/pak01_dir.vpk","core/pak01_dir.vpk","csgo_core/pak01_dir.vpk","csgo_imported/pak01_dir.vpk"):
    if os.path.exists(f"{CS}/game/{p}"): valve|={f.filename.lower() for f in VPK(f"{CS}/game/{p}")}
loose=lambda n:f"{CS_GAME}/{n}"; REF=re.compile(rb"(?=((?:materials|models|maps|sounds|soundevents|particles|panorama|postprocess|resource|scripts|weapons|characters|animgraphs|phase2|stickers|agents|effects|surfaceproperties|cubemaps)/[\w\-./]+?\.v[a-z]{2,8})(?![\w.]))",re.I)   # overlapping on purpose: a stray byte can stand in front, and "x/materials/models/y" holds two possible starts
D={n:f.read() for n,f in src.items()}; low={n.lower() for n in D}; own={}; gone={}
for n in (f"panorama/images/overheadmaps/{N}_radar_psd.vtex_c",f"resource/overviews/{N}.txt"):
    if os.path.exists(loose(n)): own[n]=open(loose(n),"rb").read()
    else: gone[n]="radar"
todo=list(D.items())+list(own.items())
while todo:
    n,b=todo.pop()
    for i in {m.end(1):0 for m in REF.finditer(b)}:
        C=[m[1].decode().lower() for m in REF.finditer(b,max(0,i-260),i) if m.end(1)==i]; C=[r if r.endswith("_c") else r+"_c" for r in C]
        if any(r in low or r in own or r in valve for r in C): continue
        r=next((r for r in C if os.path.exists(loose(r))),None)
        if r: own[r]=open(loose(r),"rb").read(); todo.append((r,own[r]))
        elif C: gone.setdefault(C[0],n)
# names cut short inside compressed data (the full name stands elsewhere in the file), and the names the light bake gave its probes before packing them into one
gone={r:n for r,n in gone.items() if not r.startswith(f"maps/{N}_baked/") and not any(x.endswith("/"+r) for X in (valve,own,low) for x in X)}
print(len(D),"files of the map,",len(own),f"of our own added ({sum(map(len,own.values()))/1e6:.0f} MB)")
for r,n in sorted(gone.items()): print("  found nowhere:",r,"<-",n)
if "--list" in sys.argv: sys.exit()
def pack(files,out):
    """one-file VPK, version 2 like CS2's own (srctools can only write big files into numbered side files)"""
    T={}; data=bytearray(); z=lambda t:(t or " ").encode()+b"\0"
    for n,d in sorted(files.items()):
        p,_,f=n.rpartition("/"); f,_,e=f.rpartition("."); T.setdefault(e,{}).setdefault(p,[]).append((f,struct.pack("<IHHIIH",zlib.crc32(d),0,0x7fff,len(data),len(d),0xffff))); data+=d
    t=b"".join(z(e)+b"".join(z(p)+b"".join(z(f)+i for f,i in L)+b"\0" for p,L in P.items())+b"\0" for e,P in T.items())+b"\0"
    h=struct.pack("<7I",0x55aa1234,2,len(t),len(data),0,48,0); m=hashlib.md5(t).digest()+hashlib.md5(b"").digest(); w=hashlib.md5(h+t); w.update(data); w.update(m)
    with open(out,"wb") as o: [o.write(x) for x in (h,t,data,m,w.digest())]
pack({**D,**own},out)
R={f.filename:f for f in VPK(out)}; bad=[n for n,b in {**D,**own}.items() if n not in R or R[n].read()!=b]
if bad: sys.exit(f"WRITTEN FILE DIFFERS: {bad[:5]}")
print(out,f"{os.path.getsize(out)/1e6:.0f} MB, sha256",hashlib.sha256(open(out,'rb').read()).hexdigest()[:16])
