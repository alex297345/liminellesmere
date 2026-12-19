"""One command: shared assets -> both games, then CS2 map -> TF2 maps.
   python build.py [assets|map|all] [--final] [--map the] [--koth koth_the_a2]
   --koth names the TF2 map and its name picks the mode: koth_... = King of the Hill (add_koth.py), cp_... = 3-point control points (add_cp.py)"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time; from paths import *
os.chdir(ROOT+"/tools"); A=argparse.ArgumentParser(); A.add_argument("what",nargs="?",default="all",choices=("assets","map","all")); A.add_argument("--final",action="store_true"); A.add_argument("--map",default="the"); A.add_argument("--koth",default="koth_the_a2"); a=A.parse_args()
STATE=BUILD+"/generated.json"; os.makedirs(BUILD,exist_ok=True); st=json.load(open(STATE)) if os.path.exists(STATE) else {}
md5=lambda p:hashlib.md5(open(p,"rb").read()).hexdigest(); T0=time.time()
def install(tmp,dst):
    """replace a generated .vmf, but keep a copy first if somebody edited it by hand"""
    if os.path.exists(dst) and st.get(dst)!=md5(dst):
        b=f"{ROOT}/maps/backup/{os.path.basename(dst)[:-4]}_{time.strftime('%Y%m%d_%H%M%S')}.vmf"; os.makedirs(os.path.dirname(b),exist_ok=True); shutil.copy2(dst,b); print("! kept the previous",os.path.basename(dst),"as",b)
    shutil.move(tmp,dst); st[dst]=md5(dst); json.dump(st,open(STATE,"w"),indent=1)
def py(*c):
    print("->"," ".join(os.path.basename(x) for x in c)); r=subprocess.run([sys.executable,*c]); 
    if r.returncode: sys.exit("FAILED: "+c[0])
VRADPP=f"{ROOT}/external/tools_plusplus/tools++_windows/vrad++.exe"      # ficool2's VRAD++ (GPU ray tracing, one pass serves HDR and LDR): see HANDOFF
def tool(exe,*c):
    r=subprocess.run([VRADPP if exe=="vrad" and os.path.exists(VRADPP) else f"{TF}/bin/{exe}.exe",*c],capture_output=True,text=True,errors="replace",cwd=TF+"/bin",creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS); return r.returncode,r.stdout+r.stderr
def compile_tf2(vmf):
    n=vmf[:-4].replace("/","\\"); g=["-game",f"{TF}/tf".replace("/","\\")]; logs=""
    s_=open(vmf).read(); alpha=set()                              # props with cut-out leaves or wire let light through the holes
    for m in set(re.findall(r'"model" "models/(shared/[^"]+)\.mdl"',s_)):
        j=f"{BUILD}/{os.path.basename(m)}/{os.path.basename(m)}.json"
        if os.path.exists(j) and any(os.path.exists(f"{TEX}/{x}/alpha.png") for x in json.load(open(j))["materials"]): alpha.add(m)
    open(vmf[:-4]+".rad","w").write("".join(f"forcetextureshadow {m}.mdl\n" for m in sorted(alpha)))
    for exe,args in(("vbsp",[]),("vvis",[] if a.final else ["-fast"]),("vrad",["-both","-StaticPropLighting","-StaticPropPolys","-TextureShadows"]+(["-final"] if a.final else []))):
        rc,l=tool(exe,*args,*g,n); logs+=l
        if rc or "LEAKED" in l.upper(): open(n+"_build.log","w").write(logs); sys.exit(f"{exe} FAILED on {os.path.basename(vmf)}, see {n}_build.log\n"+l[-800:])
    open(n+"_build.log","w").write(logs); bad=sorted({l.strip() for l in logs.splitlines() if re.search(r"not found|can't find|Error loading studio|missing|must be used on|invalid|exceeded",l,re.I) and "skybox" not in l.lower()}); print("  compiled",os.path.basename(vmf),"| problems:",bad[:8] or "none")
    full=[(m[1],float(m[2])) for m in re.finditer(r"^(\w[\w ]*?) +[\d\[].*\( *([\d.]+)%\)",logs,re.M) if float(m[2])>75]; print("  limits over 75% used:",full or "none"); over=[x for x in full if x[1]>100]; print("  *** OVER A TF2 LIMIT:",over) if over else None
    # pack the shared files this map really uses
    s=open(vmf).read(); use=set()
    def mat(v):
        use.add(v); t=open(f"{TF_CUSTOM}/{v}").read()
        for x in re.findall(r'"((?:models/)?shared/[^"]+)"',t): use.add(f"materials/{x}.vtf")
    for m in {m.lower() for m in re.findall(r'"material" "(shared/[^"]+)"',s,re.I)}: mat(f"materials/{m}.vmt")
    if '"skyname" "school_sky"' in s: use|={f"materials/skybox/school_sky{f}.{e}" for f in("rt","bk","lf","ft","up","dn") for e in("vmt","vtf")}       # the photographed sky (look.py)
    for m in set(re.findall(r'"model" "(models/shared/[^"]+)\.mdl"',s)):
        use|={m+e for e in(".mdl",".vvd",".phy",".dx90.vtx",".dx80.vtx",".sw.vtx") if os.path.exists(f"{TF_CUSTOM}/{m}{e}")}; i=json.load(open(f"{BUILD}/{os.path.basename(m)}/{os.path.basename(m)}.json")); [mat(f"materials/models/shared/{x}.vmt") for x in i["materials"]]
    if use:
        import tf2_light; hd=f"{BUILD}/light"; shutil.rmtree(hd,ignore_errors=True); lit=tf2_light.heal(n+".bsp",hd)
        l=f"{BUILD}/pack.txt"; open(l,"w").write("".join(f"{x}\n{(hd+'/'+x).replace('/',chr(92))}\n" for x in lit)+"".join(f"{u}\n{TF_CUSTOM}/{u}\n".replace("/","\\") if 0 else f"{u}\n{(TF_CUSTOM+'/'+u).replace('/',chr(92))}\n" for u in sorted(use)))
        rc,o=tool("bspzip",*g,"-addlist",n+".bsp",l.replace("/","\\"),n+"_packed.bsp")
        if not os.path.exists(n+"_packed.bsp"): sys.exit("PACK FAILED\n"+o[-800:])
        os.replace(n+"_packed.bsp",n+".bsp")
        from srctools.bsp import BSP
        have={x.lower() for x in BSP(n+".bsp").pakfile.namelist()}; miss=[u for u in use if u.lower() not in have]; print("  packed",len(use),"shared files | missing:",miss or "none")
if a.what in("assets","all"):
    import build_textures, build_props; build_textures.build()
    if not build_props.build(): sys.exit("asset problems, see above")
if a.what in("map","all"):
    v=f"{CS_CONTENT}/maps/{a.map}.vmap"; t=f"{BUILD}/tf2_{a.map}.vmf"; d=f"{ROOT}/maps/tf2_{a.map}.vmf"
    py("bounds.py",v) if os.path.exists(f"{CS}/game/csgo/pak01_dir.vpk") else print("! CS2 is half way through a Steam update: using the sizes of its models from last time"); py("vmap2vmf.py",v,t); py("check_uv.py",v,t)
    if os.path.exists(t[:-4]+"_props.json"): shutil.move(t[:-4]+"_props.json",d[:-4]+"_props.json")
    install(t,d); k=f"{BUILD}/{a.koth}.vmf"; py(next((f"add_{m}.py" for m in TF2_MODES if a.koth.startswith(m+"_school")),"add_koth.py"),d,k); py("check_spawns.py",k); py("tf2_pickups.py",k) if a.koth.startswith(("koth_school","cp_school")) else None; py("tf2_glass_sides.py",k[:-4]) if a.koth.startswith(("koth_school","cp_school")) else None; py("tf2_fast.py",k[:-4]) if a.koth.startswith(("koth_school","cp_school")) else None; kd=f"{ROOT}/maps/{a.koth}.vmf"; install(k,kd); os.path.exists(kd[:-4]+".bsp") and os.remove(kd[:-4]+".bsp"); py("walk_tf2.py",kd[:-4],f"{BUILD}/walk_{a.koth}") if a.koth.startswith(("koth_school","cp_school")) else None; compile_tf2(d) if a.final else None; compile_tf2(kd)
    g=f"{TF}/tf/maps/{a.koth}.bsp"; shutil.move(kd[:-4]+".bsp",g); print("  moved into TF2 maps:",os.path.basename(g))
    import glob
    for f in glob.glob(f"{TF_CUSTOM}/models/shared/c_{a.koth}_*"): os.remove(f)          # the merged models belong to this one map and are packed inside it
    for f in glob.glob(f"{BUILD}/c_{a.koth}_*"): shutil.rmtree(f,ignore_errors=True)
    # The notes site is NOT updated here (the user, 2026-12-19): it shows what is published and running on the game server, so only publish_release.py updates it
print("done in %ds"%(time.time()-T0))
