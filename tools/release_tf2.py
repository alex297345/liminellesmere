"""python release_tf2.py koth_school_a36 cp_school_a1 ...   server-ready copies of finished TF2 maps in release/tf2: compressed with TF2's own bspzip (281 -> 74 MB, the game reads it as it is),
plus a .bz2 of each for a FastDL web server. The maps in TF2's own folder are not touched."""
import bz2, hashlib, os, shutil, subprocess, sys; from paths import *
o=f"{ROOT}/release/tf2"; os.makedirs(o,exist_ok=True)
for n in sys.argv[1:]:
    f=f"{o}/{n}.bsp"; shutil.copy2(f"{TF}/tf/maps/{n}.bsp",f); a=os.path.getsize(f)
    r=subprocess.run([f"{TF}/bin/bspzip.exe","-game",f"{TF}/tf".replace("/","\\"),"-repack","-compress",f.replace("/","\\")],capture_output=True,text=True,errors="replace",cwd=TF+"/bin")
    if r.returncode or os.path.getsize(f)>=a: sys.exit("COMPRESSION FAILED\n"+(r.stdout+r.stderr)[-500:])
    d=open(f,"rb").read(); open(f+".bz2","wb").write(bz2.compress(d)); print(n,f"{a/1e6:.0f} MB -> {len(d)/1e6:.0f} MB, sha256",hashlib.sha256(d).hexdigest()[:16])
