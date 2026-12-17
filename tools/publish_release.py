"""ONLY WHEN THE USER SAYS "PUBLISH" (their rule, 2026-12-18). Never after a build, never by itself, no other script may call this.
python publish_release.py ["what is new"] [--dry] [--server-only]   puts the newest built maps of both games on GitHub, under Releases: the CS2 map as one file (release_cs2.py) and the newest koth_ and cp_ TF2 maps, compressed (release_tf2.py).
Commit first: the release points at the last commit, which is uploaded with it. Nothing is built here.
Then the two TF2 maps go to the user's own TF2 server and take the old versions' places in its rotation (gameserver/scripts/tf2-push-map.sh). If nobody is playing, the server changes to the new map at once; otherwise at its next map change.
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
say=[a for a in sys.argv[1:] if not a.startswith("--")]; git=lambda *a:subprocess.run(["git","-C",ROOT,*a],capture_output=True,text=True,check=True).stdout.strip(); gh=lambda *a:subprocess.run(["gh",*a],cwd=ROOT,capture_output=True,text=True,encoding="utf8")
if git("status","--porcelain") and not DRY: sys.exit("There are uncommitted changes: commit them first")
new=lambda p:max(glob.glob(f"{TF}/tf/maps/{p}_school_a*.bsp"),key=lambda f:int(re.search(r"_a(\d+)\.bsp$",f)[1])); tf=[os.path.basename(new(p))[:-4] for p in("koth","cp")]
fresh=lambda o,s:os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(s); cs=f"{ROOT}/release/cs2/the_school.vpk"; run=lambda *a:subprocess.run([sys.executable,*a],check=True)
now=server(); print(f"server now: rotation {now[2]}, playing {now[0]}, {now[1]} players. It gets: {tf}")
old=[n for n in tf if not fresh(f"{ROOT}/release/tf2/{n}.bsp",f"{TF}/tf/maps/{n}.bsp")]
if DRY and old: print("to compress first:",old)
elif old: run("release_tf2.py",*old)
if "--server-only" in sys.argv:
    if not DRY: to_server(tf)
    sys.exit()
if not DRY and not fresh(cs,f"{CS_GAME}/maps/the_school.vpk"): run("release_cs2.py")
F=[cs]+[f"{ROOT}/release/tf2/{n}.bsp" for n in tf]; day=datetime.date.today(); tags=git("ls-remote","--tags","origin").split("refs/tags/"); base=f"maps-{day}"; tag=base; k=1
while any(t.split()[0]==tag for t in tags[1:]): k+=1; tag=f"{base}-{k}"
text=f"""{say[0] if say else "The newest maps for both games."}

## CS2: `the_school.vpk`
1. Put it in `Counter-Strike Global Offensive\\game\\csgo\\maps` (Steam: right-click CS2, Manage, Browse local files).
2. Start CS2, open the console (turn it on in the game settings) and type `map the_school`.

This is for looking round on your own PC. Playing together needs the Steam Workshop. Bots cannot walk on this map.

## TF2: `{tf[0]}.bsp` (King of the Hill) and `{tf[1]}.bsp` (3 control points)
1. Put them in `Team Fortress 2\\tf\\maps`.
2. Start TF2, open the console and type `map {tf[0]}` or `map {tf[1]}`.

To join a friend's game, have the same version as the one hosting.
"""
print(tag,[f"{os.path.basename(f)} {os.path.getsize(f)/1e6:.0f} MB" if os.path.exists(f) else os.path.basename(f)+" (made when publishing)" for f in F])
if DRY: print(text); sys.exit()
git("push","origin","HEAD"); r=gh("release","create",tag,*F,"--target",git("rev-parse","HEAD"),"--title",f"Maps of {day.day} {day:%B %Y}","--notes",text); print(r.stdout,r.stderr)
if r.returncode: sys.exit(1)
to_server(tf)
