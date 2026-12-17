"""Full CS2 build of the_school.vmap with a time per stage.   python build_cs2.py logfile [--draft] [--nav]
   --nav: also build bot navigation. On this map that takes HOURS (33,000 areas: 18 min + 3 h 9 min of analysis, then bomb damage baking), so it is only done when asked.
   --draft: no visibility and no bot navigation, smaller lightmap: quick look at shapes, materials and light (the game draws everything, so it runs slower)."""
import os, re, subprocess, sys, time; from paths import *
log=sys.argv[1]; opt=lambda k,d:sys.argv[sys.argv.index(k)+1] if k in sys.argv else d; draft="--draft" in sys.argv; m=f"{CS_CONTENT}/maps/the_school.vmap"; vpk=f"{CS_GAME}/maps/the_school.vpk"
if "cs2.exe" in subprocess.run(["tasklist"],capture_output=True,text=True).stdout: sys.exit("CS2 is running: close it first")
f_=re.search(r'"StateFlags"\s+"(\d+)"',open(CS[:CS.index("/common/")]+"/appmanifest_730.acf").read()); f_ and f_[1]!="4" and sys.exit("Steam has a CS2 update waiting or running: let it finish first. (2026-12-17: a build had a file open when Steam wanted to replace it, the update stopped half way and CS2 was unusable)")
r=subprocess.run([sys.executable,"check_spawns_cs2.py"],capture_output=True,text=True).stdout.strip().splitlines(); print(r[-1]); "blocked 0" in r[-1] or sys.exit("SPAWNS BLOCKED:\n"+"\n".join(r[:6]))
a=[RC,"-nop4","-threads",str(os.cpu_count()),"-fshallow","-maxtextureres","256","-quiet","-unbufferedio","-noassert","-i",m,"-world","-bakelighting","-lightmapMaxResolution",opt("--lm","2048" if draft else "4096"),"-lightmapVRadQuality",opt("--q","0"),"-phys","-entities"]+([] if draft else ["-vis"])+(["-nav"] if "--nav" in sys.argv else [])
t0=time.time(); S=[]; p=subprocess.Popen(a,stdout=open(log,"w"),stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)   # all cores, but anything the user runs goes first
MARK=[("visibility","Building map visibility"),("lighting",r"[Ll]ightmap|Baking|VRAD"),("navigation",r"[Nn]av ?[Mm]esh|Building nav"),("geometry","Added aggregate"),("packing","VPK:")]; seen={}; pos=0
while p.poll() is None:
    time.sleep(1)
    with open(log,"rb") as f: f.seek(pos); x=f.read(); pos+=len(x)
    for n,r in MARK:
        if n not in seen and re.search(r,x.decode("utf8","replace")): seen[n]=time.time()-t0
T=time.time()-t0; o=sorted(seen.items(),key=lambda q:q[1]); print("exit",p.returncode,"| total %.1f min"%(T/60),"| first seen at (min):",{n:round(v/60,1) for n,v in o})
L=open(log,errors="replace").read(); print([l.strip() for l in L.splitlines() if " compiled, " in l][-1:]); print([l.strip() for l in L.splitlines() if re.search(r"(took|in) [\d.]+ ?s",l) and float(re.search(r"(?:took|in) ([\d.]+)",l)[1])>15])
ok=os.path.exists(vpk) and os.path.getmtime(vpk)>t0; print("fresh map file" if ok else "*** NO NEW MAP FILE")
if ok and not draft and os.path.exists(f"{ROOT}/notes_site/private/online.json"): print("public notes site:",flush=True); subprocess.run([sys.executable,"publish_notes.py","--views"])   # new top views, doors and date; in-game pictures only after someone looked at them (--pictures)
