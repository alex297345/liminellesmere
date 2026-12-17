"""python publish_release.py ["what is new"] [--dry]   puts the newest built maps of both games on GitHub, under Releases: the CS2 map as one file (release_cs2.py) and the newest koth_ and cp_ TF2 maps, compressed (release_tf2.py).
Commit first: the release points at the last commit, which is uploaded with it. Nothing is built here."""
import datetime, glob, os, re, subprocess, sys; from paths import *
say=[a for a in sys.argv[1:] if not a.startswith("--")]; git=lambda *a:subprocess.run(["git","-C",ROOT,*a],capture_output=True,text=True,check=True).stdout.strip(); gh=lambda *a:subprocess.run(["gh",*a],cwd=ROOT,capture_output=True,text=True,encoding="utf8")
if git("status","--porcelain"): sys.exit("There are uncommitted changes: commit them first")
new=lambda p:max(glob.glob(f"{TF}/tf/maps/{p}_school_a*.bsp"),key=lambda f:int(re.search(r"_a(\d+)\.bsp$",f)[1])); tf=[os.path.basename(new(p))[:-4] for p in("koth","cp")]
fresh=lambda o,s:os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(s); cs=f"{ROOT}/release/cs2/the_school.vpk"; run=lambda *a:subprocess.run([sys.executable,*a],check=True)
old=[n for n in tf if not fresh(f"{ROOT}/release/tf2/{n}.bsp",f"{TF}/tf/maps/{n}.bsp")]
if old: run("release_tf2.py",*old)
if not fresh(cs,f"{CS_GAME}/maps/the_school.vpk"): run("release_cs2.py")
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
print(tag,[f"{os.path.basename(f)} {os.path.getsize(f)/1e6:.0f} MB" for f in F])
if "--dry" in sys.argv: print(text); sys.exit()
git("push","origin","HEAD"); r=gh("release","create",tag,*F,"--target",git("rev-parse","HEAD"),"--title",f"Maps of {day.day} {day:%B %Y}","--notes",text); print(r.stdout,r.stderr)
if r.returncode: sys.exit(1)
