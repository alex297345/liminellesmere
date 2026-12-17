"""python open_cs2.py [x y z [pitch yaw]]   opens CS2 on the_school for the user, flying (noclip), and leaves it running with their own window settings"""
import ctypes, os, re, socket, subprocess, sys, time; from paths import *
if "cs2.exe" in subprocess.run(["tasklist"],capture_output=True,text=True).stdout: sys.exit("CS2 is already running")
PORT=29010; CL=f"{CS}/game/csgo/console.log"; open(CL,"w").close()
p=subprocess.Popen([f"{CS}/game/bin/win64/cs2.exe","-tools","-addon",ADDON,"-insecure","-novid","-condebug","-netconport",str(PORT),"+sv_cheats","1"],cwd=f"{CS}/game/bin/win64",creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP|getattr(subprocess,"CREATE_BREAKAWAY_FROM_JOB",0),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); s=None
def cmd(c,t=.4):
    s.sendall((c+"\n").encode()); s.settimeout(t); d=b""
    try:
        while 1:
            x=s.recv(65536); d+=x
            if not x: break
    except OSError: pass
    return d.decode("utf8","replace")
tail=lambda:open(CL,encoding="utf8",errors="replace").read()
for k in range(60):
    time.sleep(2)
    try: s=socket.create_connection(("127.0.0.1",PORT),2); break
    except OSError: pass
if not s: sys.exit("no connection to the game console")
t0=time.time()
while "CSGO_GAME_UI_STATE_MAINMENU" not in tail() and time.time()-t0<60: time.sleep(1)
n=len(tail()); cmd(f"map_workshop {ADDON} the_school"); t0=time.time()
while time.time()-t0<200 and not re.search(r"SIGNONSTATE_FULL|Host activate: Loading \(the_school\)",tail()[n:]): time.sleep(1)
time.sleep(22); U=ctypes.windll.user32; W=[]
def f(h,_):
    g=ctypes.c_ulong(); U.GetWindowThreadProcessId(h,ctypes.byref(g)); b=ctypes.create_unicode_buffer(200); U.GetWindowTextW(h,b,200)
    if g.value==p.pid and U.IsWindowVisible(h): W.append((h,b.value))
    return True
U.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)(f),0)
for h,t in W: U.ShowWindow(ctypes.c_void_p(h),6 if "Counter-Strike" not in t else 9)
for h,t in W:
    if "Counter-Strike" in t: U.keybd_event(0x12,0,0,0); U.keybd_event(0x12,0,2,0); U.SetForegroundWindow(ctypes.c_void_p(h))
for c in("sv_cheats 1","mp_warmup_end","mp_freezetime 0","mp_roundtime 60","mp_roundtime_defuse 60","mp_ignore_round_win_conditions 1","bot_kick","jointeam 3 1"): cmd(c)
time.sleep(5); a=[x for x in sys.argv[1:]] or ["1800","-5600","140","0","95"]
r=cmd("noclip",1); print("noclip:",re.findall(r"noclip[^\n]*",r,re.I)[:3]); cmd(f"setpos_exact {a[0]} {a[1]} {a[2]}"); cmd(f"setang_exact {a[3] if len(a)>3 else 0} {a[4] if len(a)>4 else 0} 0"); time.sleep(2)
g=re.findall(r"setpos [^\n]*",cmd("getpos",1)); time.sleep(2); g2=re.findall(r"setpos [^\n]*",cmd("getpos",1)); print(g[-1:],g2[-1:],"(same height twice = flying)"); print([t for _,t in W],"left running, pid",p.pid)
