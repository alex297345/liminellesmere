"""ONLY WHEN THE USER SAYS "PUBLISH" (their rule, 2026-12-18). Never after a build, never by itself, no other script may call this.
python publish_release.py ["what is new" | --notes-file docs/release_notes_draft.md] [--name "short title"] [--dry] [--server-only]
First it BUILDS whatever is out of date, so that all maps show the same school: the CS2 map (about 7 minutes, CS2 must be closed) and every TF2 mode in paths.TF2_MODES (about 8 minutes each, each gets the next version number). That is why it runs only on request.
Then the maps go on GitHub under Releases: the CS2 map as one file (release_cs2.py) and the newest TF2 map of every mode, compressed (release_tf2.py).
Commit your own changes first; what the builds change is committed here. Props and textures are not checked: run build_assets_only.bat yourself if those changed.
Then the TF2 maps go to the user's own TF2 server and take the old versions' places in its rotation (gameserver/scripts/tf2-push-map.sh). If nobody is playing, the server changes to the new map at once; otherwise at its next map change.
The CS2 map does not go to a server: CS2 servers take custom maps from the Steam Workshop only. --server-only: just the server part, after a failed try. --dry: shows everything, changes nothing."""
import datetime, glob, os, re, subprocess, sys; from paths import *
DRY="--dry" in sys.argv; GS="C:/Users/alex2/gameserver"; BASH="C:/Program Files/Git/bin/bash.exe"
HOST=re.search(r"^host=(\S+)",open(f"{GS}/scripts/tf2-push-map.sh",encoding="utf8").read(),re.M)[1]          # kept in the server's own folder: this repository is public
ssh=lambda c:subprocess.run(["ssh","-o","BatchMode=yes","-o","ConnectTimeout=10",HOST,c],capture_output=True,text=True,errors="replace")
def server():
    """what the server runs now: (map, players, rotation)"""
    r=ssh("sudo tf2-rcon status; echo ==; sudo cat /srv/tf2/server/tf/cfg/mapcycle.txt")
    m,p=re.search(r"^map +: (\S+)",r.stdout,re.M),re.search(r"^players +: (\d+) humans",r.stdout,re.M)
    if r.returncode or not m or not p: sys.exit("The TF2 server does not answer, nothing was published.\n"+(r.stderr or r.stdout)[-300:])
    return m[1],int(p[1]),r.stdout.split("==\n")[-1].split()
def to_server(names):
    for n in names:
        r=subprocess.run([BASH,f"{GS}/scripts/tf2-push-map.sh",f"{ROOT}/release/tf2/{n}.bsp"],capture_output=True,text=True,errors="replace"); print(r.stdout.strip())
        if r.returncode: sys.exit(f"SERVER NOT UPDATED with {n}: {r.stderr.strip()[-300:]}\nFix it, then run with --server-only")
    import filecmp, shutil                                                    # the user's own TF2 must hold the very same file, or joining the server says "map differs"
    for n in names:
        a,b=f"{ROOT}/release/tf2/{n}.bsp",f"{TF}/tf/maps/{n}.bsp"
        if filecmp.cmp(a,b,False): continue
        try: shutil.copy2(a,b+".new"); os.replace(b+".new",b); print("own TF2 folder: same file as the server now,",n)
        except OSError as e: os.path.exists(b+".new") and os.remove(b+".new"); print(f"! own TF2 folder still has the big {n} (TF2 running?): joining the server will say the map differs. Run --server-only again later. {e}")
    m,p,cyc=server()
    if not set(names)<=set(cyc): sys.exit(f"SERVER ROTATION IS WRONG: {cyc}")
    if m not in names and not p: ssh(f"sudo tf2-rcon changelevel {names[0]}"); import time; time.sleep(25); m,p,cyc=server()
    print(f"server: rotation {cyc}, playing {m}, {p} players"+("" if m in names else " (people are on it: it goes to the new maps at the next map change)"))
say=[a for i,a in enumerate(sys.argv[1:],1) if not a.startswith("--") and sys.argv[i-1] not in("--name","--notes-file")]; git=lambda *a:subprocess.run(["git","-C",ROOT,*a],capture_output=True,text=True,check=True).stdout.strip(); gh=lambda *a:subprocess.run(["gh",*a],cwd=ROOT,capture_output=True,text=True,encoding="utf8")
if git("status","--porcelain") and not DRY: sys.exit("There are uncommitted changes: commit them first")
# ---- what is out of date ----
mt=lambda f:os.path.getmtime(f) if os.path.exists(f) else 0; T=lambda *n:max(mt(f"{ROOT}/tools/{x}") for x in n)
num=lambda f:int(re.search(r"_a(\d+)\.bsp$",f)[1]); have=lambda p:sorted(glob.glob(f"{TF}/tf/maps/{p}_school_a*.bsp"),key=num)
orig,school,vpk=f"{CS_CONTENT}/maps/the.vmap",f"{CS_CONTENT}/maps/the_school.vmap",f"{CS_GAME}/maps/the_school.vpk"
todo=[]; regen=mt(orig)>mt(school) or T("school_build.py",*[os.path.basename(f) for f in glob.glob(f"{ROOT}/tools/school_[0-9]*.py")])>mt(school)
if regen: todo.append(("the school from the original map and the area scripts","school_build.py",[]))
# Published CS2 maps are baked at lighting quality 2 (user, 2026-12-20): at the everyday quality 0 big surfaces come out mottled. Quality 2 takes about 47 minutes instead of 7,
# so everyday builds stay at 0 and build_cs2.py notes in build/cs2_quality.txt what the map file on disk was baked at.
qf=f"{BUILD}/cs2_quality.txt"; q2=os.path.exists(qf) and open(qf).read().strip()=="2"
if regen or mt(school)>mt(vpk) or not q2: todo.append(("CS2 map at publishing quality, about 50 minutes","build_cs2.py",[f"{BUILD}/cs2_publish.log","--q","2"]))
for p in TF2_MODES:
    L=have(p); src=max(mt(school),T("vmap2vmf.py",f"add_{p}.py","tf2_pickups.py","tf2_fast.py","tf2_glass_sides.py","tf2_light.py"))
    if regen or not L or mt(L[-1])<src: n=f"{p}_school_a{num(L[-1])+1 if L else 1}"; todo.append((f"TF2 {TF2_MODES[p]} as {n}, about 8 minutes","build.py",["map","--map","the_school","--koth",n]))
print("to build first:",[t[0] for t in todo] or "nothing, every map is up to date")
if todo and not DRY and "--server-only" not in sys.argv:
    if any(t[1]=="build_cs2.py" for t in todo) and "cs2.exe" in subprocess.run(["tasklist"],capture_output=True,text=True).stdout: sys.exit("CS2 is open: close it first, the CS2 map has to be built")
    for what,script,args in todo:
        print("building:",what,flush=True)
        if subprocess.run([sys.executable,script,*args],cwd=f"{ROOT}/tools").returncode: sys.exit(f"BUILD FAILED ({what}): nothing was published")
    if git("status","--porcelain"): git("add","-A"); git("commit","-q","-m","Maps built for release\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>")
new=lambda p:max(glob.glob(f"{TF}/tf/maps/{p}_school_a*.bsp"),key=lambda f:int(re.search(r"_a(\d+)\.bsp$",f)[1])); tf=[os.path.basename(new(p))[:-4] for p in TF2_MODES if have(p)]
fresh=lambda o,s:os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(s); cs=f"{ROOT}/release/cs2/the_school.vpk"; run=lambda *a:subprocess.run([sys.executable,*a],check=True)
now=server(); print(f"server now: rotation {now[2]}, playing {now[0]}, {now[1]} players. It gets: {tf}")
old=[n for n in tf if not fresh(f"{ROOT}/release/tf2/{n}.bsp",f"{TF}/tf/maps/{n}.bsp")]
if DRY and old: print("to compress first:",old)
elif old: run("release_tf2.py",*old)
if "--server-only" in sys.argv:
    if not DRY: to_server(tf)
    sys.exit()
if not DRY and not fresh(cs,f"{CS_GAME}/maps/the_school.vpk"): run("release_cs2.py")
F=[cs]+[f"{ROOT}/release/tf2/{n}.bsp" for n in tf]; day=datetime.date.today(); tags=git("ls-remote","--tags","origin").split("refs/tags/")
# Version numbers instead of dates (user, 2026-12-20): v0.N while the school is unfinished. The three dated releases of December 2026 count as v0.1 to v0.3, so the first numbered one is v0.4.
# --name "A real sky and real ground" becomes the title "v0.4: A real sky and real ground". --notes-file F: the text comes from F (everything after its first line that is just ---; {TF2} becomes the TF2 map names).
vs=[int(m[1]) for t in tags[1:] if (m:=re.match(r"v0\.(\d+)$",t.split()[0]))]; tag=f"v0.{max(vs)+1 if vs else 4}"; opt=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else None; name=opt("--name"); title=f"{tag}: {name}" if name else tag
if opt("--notes-file"): nf=open(opt("--notes-file"),encoding="utf8").read(); say=[re.split(r"^---\s*$",nf,maxsplit=1,flags=re.M)[-1].strip().replace("{TF2}"," and ".join(f"`{n}`" for n in tf))]
text=f"""{say[0] if say else "The newest maps for both games."}

## CS2: `the_school.vpk`
1. Put it in `Counter-Strike Global Offensive\\game\\csgo\\maps` (Steam: right-click CS2, Manage, Browse local files).
2. In Steam, right-click Counter-Strike 2, choose Properties, and type `-insecure` in the Launch Options box. CS2 refuses any map that is not from the Workshop unless it is started this way (tried on 2026-12-19: without it you land back on the main menu).
3. Start CS2, open the console (turn it on in the game settings) and type `map the_school`.
4. When you are done, delete `-insecure` from the Launch Options again. While it is there you cannot join normal online games.

This is for looking round on your own PC. Playing together needs the Steam Workshop. Bots cannot walk on this map.

## TF2: {", ".join(f"`{n}.bsp` ({TF2_MODES[n.split(chr(95))[0]]})" for n in tf)}
1. Put them in `Team Fortress 2\\tf\\maps`.
2. Start TF2, open the console and type `map` and the name, for example `map {tf[0]}`.

To join a friend's game, have the same version as the one hosting.
"""
print(title,"|",[f"{os.path.basename(f)} {os.path.getsize(f)/1e6:.0f} MB" if os.path.exists(f) else os.path.basename(f)+" (made when publishing)" for f in F])
if DRY: print(text); print("then: TF2 server, then the notes site (top views, doors, spawns, pickups of these maps)"); sys.exit()
git("push","origin","HEAD"); r=gh("release","create",tag,*F,"--target",git("rev-parse","HEAD"),"--title",title,"--notes",text); print(r.stdout,r.stderr)
if r.returncode: sys.exit(1)
to_server(tf)
# the notes site shows what is published and on the game server, nothing newer (the user, 2026-12-19): new top views, doors, spawns and pickups of exactly these maps
if os.path.exists(f"{ROOT}/notes_site/private/online.json"):
    print("notes site:",flush=True); n=subprocess.run([sys.executable,"publish_notes.py","--views"],cwd=f"{ROOT}/tools").returncode; print("! the release and the server are done, but the notes site was NOT updated: run `python publish_notes.py --views`") if n else print("notes site updated")
    if git("status","--porcelain"): git("add","-A"); git("commit","-q","-m","Notes site as published\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"); git("push","origin","HEAD")
