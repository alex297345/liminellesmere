"""python fps_tf2.py map [map ...]     real frame rates in TF2: starts the game (Steam running, TF2 closed), stands at the same spots on each map and turns a full circle (recorded, then replayed with timedemo).
   The user's settings (config.cfg and the video settings in the registry) are put back afterwards."""
import os, re, shutil, subprocess, sys, time; from paths import *
SPOTS=[("library yard",620,-2180),("front courtyard",368,-4300),("courts",400,3300),("street front",700,-6880)]
YAW=[200,90,270,270,90,0,270]; Z={"hall":90}; C=f"{TF}/tf/custom/zz_school_fps"; LOG=f"{TF}/tf/console.log"; CFG=f"{TF}/tf/cfg/config.cfg"; REG=r"HKCU\Software\Valve\Source\tf\Settings"
if re.search(r"tf_win64|hl2\.exe",subprocess.run(["tasklist"],capture_output=True,text=True).stdout): sys.exit("TF2 is running: close it first")
keep=open(CFG,"rb").read(); bak=f"{BUILD}/tf2_video.reg"; subprocess.run(["reg","export",REG,bak,"/y"],capture_output=True); old=os.path.exists(LOG) and os.path.getsize(LOG) or 0
import ctypes; from ctypes import wintypes as wt
U=ctypes.WinDLL("user32",use_last_error=True); U.SendMessageTimeoutW.argtypes=[wt.HWND,wt.UINT,ctypes.c_size_t,ctypes.c_void_p,wt.UINT,wt.UINT,ctypes.c_void_p]; U.FindWindowW.restype=wt.HWND
class CDS(ctypes.Structure): _fields_=[("d",ctypes.c_size_t),("n",wt.DWORD),("p",ctypes.c_char_p)]
def say(c):
    """a console command to the running game (the engine's own -hijack channel)"""
    h=U.FindWindowW("Valve001",None); b=c.encode()+b"\0"; s=CDS(0,len(b),b); return bool(h) and bool(U.SendMessageTimeoutW(h,0x4A,0,ctypes.addressof(s),2,20000,None))
def run(m):
    start=os.path.getsize(LOG) if os.path.exists(LOG) else 0
    def log():
        if not os.path.exists(LOG): return ""
        with open(LOG,"rb") as f: f.seek(min(start,os.path.getsize(LOG))); return f.read().decode("utf8","replace")
    def until(s,n,T):
        t=time.time()
        while time.time()-t<T and p.poll() is None:
            if len(re.findall(s,log()))>=n: return True
            time.sleep(.5)
        return False
    p=subprocess.Popen([f"{TF}/tf_win64.exe","-steam","-game","tf","-insecure","-novid","-nojoy","-windowed","-noborder","-w","1280","-h","720","-condebug","-console","+map",m],cwd=TF); R={}
    try:
        ready=until(r"connected|Redownloading all lightmaps",1,240); time.sleep(20)
        for c in("engine_no_focus_sleep 0","sv_cheats 1","mat_vsync 0","fps_max 0","mp_waitingforplayers_cancel 1","closedwelcomemenu","jointeam red","joinclass scout","closedwelcomemenu","jointeam red","joinclass scout"): say(c); time.sleep(2)
        time.sleep(5)
        for c in("noclip","god","r_drawviewmodel 0","cl_drawhud 0"): say(c); time.sleep(.5)
        if os.environ.get("CPUS"): k32=ctypes.WinDLL("kernel32"); h_=k32.OpenProcess(0x600,False,p.pid); k32.SetProcessAffinityMask(ctypes.c_void_p(h_),ctypes.c_size_t(int(os.environ["CPUS"],16)))       # fewer, slower cores: stands in for an older PC
        say("cl_showfps 2")
        for k,q in enumerate([v.split(",") for v in os.environ.get("VIEWS","").split(";") if v]):      # VIEWS="x,y,feet,heading;...": just these pictures
            say(f"setpos {q[0]} {q[1]} {q[2]}"); say(f"setang 0 {q[3]} 0"); time.sleep(2); say("jpeg %s_view%02d 92"%(m,k)); time.sleep(.6); R[str(k)]=1.
        for k,(n,x,y) in enumerate([] if os.environ.get("VIEWS") else SPOTS):                     # the game's own counter, read from the picture (timerefresh crashes today's TF2, timedemo counts loading time)
            for a in range(0,360,45):
                say(f"setpos {x} {y} {Z.get(n,66)-64}"); say(f"setang 0 {a} 0"); time.sleep(2.6); say("jpeg %s%s_%02d_%03d 92"%(m,os.environ.get("TAG",""),k,a)); time.sleep(.5); R[n]=1.
        if not any(R.values()): print(m,"ready",ready,"NO RESULT\n",log()[-1500:])
        say("quit"); p.wait(40)
    except subprocess.TimeoutExpired: pass
    finally:
        if p.poll() is None: p.terminate(); p.wait(20)
        import glob; [os.remove(f) for f in glob.glob(f"{TF}/tf/fpstest_*.dem")]
    return R
try:
    A={m:run(m) for m in sys.argv[1:]}
finally:
    open(CFG,"wb").write(keep); subprocess.run(["reg","import",bak],capture_output=True)
print("pictures with the counter (top right): tf/screenshots/<map><TAG>_NN_heading.jpg")
