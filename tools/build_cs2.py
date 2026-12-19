"""Full CS2 build of the_school.vmap with a time per stage.   python build_cs2.py logfile [--draft] [--nav] [--nocubemaps]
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
if ok: open(f"{BUILD}/cs2_quality.txt","w").write("draft" if draft else opt("--q","0"))       # which lighting quality the map file on disk has: publish_release.py only ships quality 2
if ok and not draft and "--nocubemaps" not in sys.argv:
    # Reflections. The compiler bakes light but no reflection pictures: the GAME takes them (-buildcubemaps), one per probe, and puts them into the map file itself
    # (maps/the_school/cubemaps/env_cubemap_array.vtex_c). Without this step glass and shiny floors mirror nothing. Found 2026-12-19. CS2 pops up for under a minute and closes itself.
    import glob; VID=[(f,open(f,"rb").read()) for f in glob.glob("C:/Program Files (x86)/Steam/userdata/*/730/local/cfg/cs2_video*.txt")]; cl=f"{CS}/game/csgo/console.log"; open(cl,"w").close()
    g=subprocess.Popen([f"{CS}/game/bin/win64/cs2.exe","-tools","-addon",ADDON,"-insecure","-novid","-windowed","-noborder","-w","1280","-h","720","-condebug","-buildcubemaps","+map_workshop",ADDON,"the_school"],cwd=f"{CS}/game/bin/win64")
    try: g.wait(480)
    except subprocess.TimeoutExpired: g.terminate(); g.wait(30)
    time.sleep(3); [open(f,"wb").write(d) for f,d in VID]; C=open(cl,encoding="utf8",errors="replace").read(); n=re.search(r"Building (\d+) cubemaps",C)
    print("reflections:",n[1]+" probes photographed" if n and "Zipping" in C else "*** NOT BAKED, see game/csgo/console.log")
# The notes site is not updated by a build any more (2026-12-19): publish_release.py does it, so the site matches what is published
