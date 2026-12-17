"""python publish_notes.py [--views] [--pictures DIR] [--no-upload]     makes the public notes site from the current map and puts it online
   --views: new top views and door list from the_school.vmap first (Blender, some minutes)
   --pictures DIR: take the in-game pictures of a shots_cs2.py run (NN_name.png) into the site
   --no-upload: only make notes_site/public, for `npx wrangler dev`.   Before the site is online (notes_site/private/online.json missing) it never uploads.
   The aerial photo is left out on purpose: its source may not allow showing it publicly."""
import ast, datetime, glob, json, os, re, shutil, subprocess, sys; from PIL import Image, ImageStat; from paths import *
P=f"{ROOT}/notes_page"; S=f"{ROOT}/notes_site"; O=f"{S}/public"; PY=sys.executable
HIDE={0:"a recording program's panel covers the corner: take it again"}                # pictures not fit to show; black ones are found below
if "--views" in sys.argv:
    t=f"{ROOT}/build/views"; os.makedirs(t,exist_ok=True); b=os.environ.get("BLENDER") or next(iter(sorted(glob.glob("C:/Program Files/Blender Foundation/Blender*/blender.exe"))[::-1]),None) or sys.exit("Blender not found")
    for n in("roofs","inside"):
        if os.path.exists(f"{t}/{n}.png"): os.remove(f"{t}/{n}.png")
    subprocess.run([b,"-b","-P",f"{ROOT}/tools/mapview.py","--",f"{CS_CONTENT}/maps/the_school.vmap",t],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for n in("roofs","inside"):
        if not os.path.exists(f"{t}/{n}.png"): sys.exit(f"NO NEW TOP VIEW ({n})")
        Image.open(f"{t}/{n}.png").convert("RGB").save(f"{P}/img/{n}.jpg",quality=85)
    subprocess.run([PY,"export_doors.py"],check=True)
if "--pictures" in sys.argv:
    d=sys.argv[sys.argv.index("--pictures")+1]; src=open("shots_cs2.py",encoding="utf8").read(); i=src.index("SHOTS=[")+6; tree=ast.parse(src); V=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and n.targets[0].id=="SHOTS")
    for f in glob.glob(f"{d}/*.png"):
        m=re.match(r"(\d+)_",os.path.basename(f))
        if m and int(m[1])<len(V): Image.open(f).convert("RGB").save(f"{P}/shots/{int(m[1]):02d}.jpg",quality=85); HIDE.pop(int(m[1]),None) if int(m[1]) else None
    json.dump([[n[0].upper()+n[1:],e[0],e[1],l[0],l[1]] for n,e,l in V],open(f"{P}/shots.json","w"))
subprocess.run([PY,"export_modes.py"],check=True)                                       # spawns, points and pickups of CS2 and of the newest finished TF2 maps
modes=json.load(open(f"{P}/modes.json",encoding="utf8")); shots=json.load(open(f"{P}/shots.json")); plan=json.load(open(f"{P}/plan.json"))
shutil.copytree(f"{S}/page",O,dirs_exist_ok=True); [os.makedirs(f"{O}/{q}",exist_ok=True) for q in("img","shots")]   # in place: a running test server loses files when the folder is replaced
for n in("roofs","inside"): shutil.copy2(f"{P}/img/{n}.jpg",f"{O}/img")
for i,s in enumerate(shots):
    f=f"{P}/shots/{i:02d}.jpg"; why=HIDE.get(i) or (not os.path.exists(f) and "no picture") or (max(ImageStat.Stat(Image.open(f).resize((64,36))).mean)<8 and "black")
    if why:
        print(f"picture {i} ({s[0]}) left out: {why}"); shots[i]=None
        if os.path.exists(f"{O}/shots/{i:02d}.jpg"): os.remove(f"{O}/shots/{i:02d}.jpg")
    else: shutil.copy2(f,f"{O}/shots")
d=datetime.datetime.fromtimestamp(max(os.path.getmtime(f"{P}/img/{n}.jpg") for n in("roofs","inside")))
open(f"{O}/mapdata.js","w",encoding="utf8").write("window.MAPDATA="+json.dumps(dict(shots=shots,plan=plan,modes=modes,updated=f"Map of {d.day} {d:%B %Y}"),separators=(",",":"))+";\n")
print("site made:",sum(s is not None for s in shots),"pictures,",len(plan["doors"]),"doors,",f"{sum(os.path.getsize(f) for f in glob.glob(O+'/**/*',recursive=True) if os.path.isfile(f))/1e6:.0f} MB")
if "--no-upload" in sys.argv or not os.path.exists(f"{S}/private/online.json"): print("not uploaded"+("" if "--no-upload" in sys.argv else ": the site is not online yet (see notes_site/README.md)")); sys.exit()
r=subprocess.run("npx wrangler deploy",shell=True,cwd=S,capture_output=True,text=True,encoding="utf8",errors="replace"); print(r.stdout[-600:] if not r.returncode else "UPLOAD FAILED\n"+(r.stdout+r.stderr)[-1500:]); sys.exit(r.returncode)
