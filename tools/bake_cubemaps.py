"""Re-photograph the reflection probes of the built CS2 map without rebuilding it (the last step of build_cs2.py on its own). CS2 pops up for under a minute.   python bake_cubemaps.py"""
import glob, re, subprocess, time; from paths import *
VID=[(f,open(f,"rb").read()) for f in glob.glob("C:/Program Files (x86)/Steam/userdata/*/730/local/cfg/cs2_video*.txt")]; cl=f"{CS}/game/csgo/console.log"; open(cl,"w").close()
g=subprocess.Popen([f"{CS}/game/bin/win64/cs2.exe","-tools","-addon",ADDON,"-insecure","-novid","-windowed","-noborder","-w","1280","-h","720","-condebug","-buildcubemaps","+map_workshop",ADDON,"the_school"],cwd=f"{CS}/game/bin/win64")
try: g.wait(480)
except subprocess.TimeoutExpired: g.terminate(); g.wait(30)
time.sleep(3); [open(f,"wb").write(d) for f,d in VID]; C=open(cl,encoding="utf8",errors="replace").read(); n=re.search(r"Building (\d+) cubemaps",C)
print("reflections:",n[1]+" probes photographed" if n and "Zipping" in C else "*** NOT BAKED, see game/csgo/console.log")
