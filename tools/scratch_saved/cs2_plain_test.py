"""Load a map in NORMAL CS2 (started through Steam, no -insecure, no tools), the way a friend would after downloading it.   python cs2_plain_test.py the_school out.png
   Types `map <name>` into the console, waits, saves a picture and the end of the console log. Puts the user's video settings back."""
import glob, os, socket, subprocess, sys, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/.."); from PIL import ImageGrab; from paths import *
name,out=sys.argv[1],sys.argv[2]; PORT=29011; LOG=f"{CS}/game/csgo/console.log"
if "cs2.exe" in subprocess.run(["tasklist"],capture_output=True,text=True).stdout: sys.exit("CS2 is already running")
VID=[(f,open(f,"rb").read()) for f in glob.glob("C:/Program Files (x86)/Steam/userdata/*/730/local/cfg/cs2_video*.txt")]; open(LOG,"w").close()
subprocess.Popen(["C:/Program Files (x86)/Steam/steam.exe","-applaunch","730","-novid","-windowed","-noborder","-w","1280","-h","720","-x","0","-y","0","-condebug","-netconport",str(PORT)]); s=None
tail=lambda:open(LOG,encoding="utf8",errors="replace").read()
try:
    for k in range(90):
        time.sleep(2)
        try: s=socket.create_connection(("127.0.0.1",PORT),2); break
        except OSError: pass
    if s is None: sys.exit("no console connection")
    t0=time.time()
    while time.time()-t0<90 and "CSGO_GAME_UI_STATE_MAINMENU" not in tail(): time.sleep(1)
    time.sleep(4); n0=len(tail()); s.sendall(("map "+name+"\n").encode()); t0=time.time(); ok=False
    while time.time()-t0<120:
        time.sleep(2); L=tail()[n0:]
        if "SIGNONSTATE_FULL" in L or "Host activate" in L: ok=True; break
        if "not found" in L.lower() or "CSGO_GAME_UI_STATE_LOADINGSCREEN -> CSGO_GAME_UI_STATE_MAINMENU" in L: break
    time.sleep(20 if ok else 3); ImageGrab.grab((0,0,1280,720)).save(out); print("LOADED" if ok else "DID NOT LOAD"); print(tail()[n0:][:3000])
finally:
    if s:
        try: s.sendall(b"quit\n")
        except OSError: pass
    time.sleep(12); [open(f,"wb").write(d) for f,d in VID]
