"""Take in-game CS2 screenshots of the_school from a list of viewpoints.
   python shots_cs2.py outdir [first [last]]      Steam must be running and CS2 closed. Starts CS2 in a window without VAC (-insecure), drives it through its local console port, closes it again."""
import ctypes, json, math, os, re, socket, subprocess, sys, time; from PIL import ImageGrab; from paths import *
SHOTS=[("entrance sign",(-2110,-7560,110),(-2145,-6830,50)),("driveway gates",(2300,-7480,120),(2500,-5400,90)),("front lawn and fence",(700,-6880,90),(760,-5800,90)),("shelter",(2250,-5800,80),(2700,-5420,60)),("front path",(1700,-5460,84),(1590,-3700,90)),("cabbage trees",(1740,-4200,84),(1830,-3300,120)),
("covered walkway",(1640,-2300,80),(1660,-3100,80)),("handball court and sail",(640,-2330,84),(900,-1500,110)),("library deck",(920,-1640,112),(150,-1440,90)),("library computers",(-470,-860,98),(300,-1200,70)),("library reading table",(1390,-860,98),(400,-1150,66)),("library shelves",(560,-1270,98),(1300,-860,80)),
("yard umbrellas",(-960,-760,84),(-800,700,90)),("hall",(-1700,-1000,90),(-2400,600,100)),("yard courtyard",(230,-560,96),(520,380,60)),("asphalt court",(2010,1180,90),(3300,1150,70)),("planter and seats",(3700,1320,84),(3100,980,80)),("north block steps",(2860,1060,84),(2690,1440,86)),
("dartboard room",(4060,700,92),(4300,405,104)),("music room",(4030,1200,92),(4400,1440,80)),("workbench room",(4030,1760,92),(4440,1990,80)),("blue chair classroom",(2230,1462,92),(2640,1800,84)),("computer room",(840,2300,92),(360,2700,74)),("empty classroom",(1180,2700,92),(1800,2440,80)),("south block classroom",(2090,650,92),(2620,200,74)),
("long building lane",(3800,1300,84),(3950,500,80)),("courts",(400,3300,110),(2600,4600,30)),("playground",(-300,3700,100),(-1000,4200,50)),("canteen ramp",(-1010,-3950,84),(-850,-3150,84)),("woodchip yard",(-960,-3700,84),(-780,-5200,80)),("timber porch",(-1330,-2720,84),(-1740,-2380,90)),("office",(2690,-4940,92),(2200,-4600,66)),("garden walk",(1950,1200,84),(1840,-600,70)),("front courtyard",(240,-4980,90),(520,-3900,70)),
# 34 on: rooms and edges from the user's notes, December 2026
("science room front",(1330,-3600,96),(960,-4200,60)),("science room yard",(900,340,96),(1300,1150,60)),("office front",(1340,-4570,96),(1150,-4440,60)),("entry lobby",(950,-4290,96),(1080,-4560,70)),("digital technologies",(1330,-3150,96),(700,-2760,66)),("staff room",(1330,-5390,96),(850,-5680,66)),("bathroom",(340,-5390,96),(700,-5640,60)),("classroom groups front",(-80,-3600,96),(-470,-4150,60)),("classroom rows south block",(60,1390,96),(1250,1640,66)),
("home economics",(3740,-3500,96),(3050,-3560,60)),("art room",(2070,-2560,96),(2460,-3120,60)),("metalwork",(3480,-1680,96),(3850,-3000,60)),("woodwork",(3880,-1480,96),(2300,-1200,60)),("west classroom",(-2500,-3200,66),(-2860,-2700,30)),("backstage",(-2700,-940,70),(-2850,300,50)),("compound",(-2330,-1940,70),(-2850,-1250,80)),("compound roofs",(-1900,-2350,90),(-2600,-1500,170)),("driveway sheds",(5440,2300,110),(4950,700,60)),
("neighbours",(-2700,-4300,160),(-4600,-5400,90)),("field strip",(-4700,3300,130),(-5600,4900,0)),("front courtyard doors",(100,-4250,90),(-32,-4500,90)),("red building entry",(2980,-2700,90),(3424,-2800,90)),("across the street",(900,-7300,100),(300,-9800,80)),("down the street",(3800,-7450,100),(-2000,-7650,70)),("band room",(-2510,900,90),(-3150,560,50)),("band practice and store",(-3130,350,90),(-3140,-900,50)),("boys changing room",(-2510,-1640,80),(-2800,-1960,40)),("girls changing room",(-2510,-1540,80),(-2800,-1220,40)),("changing room passage",(-2376,-1960,80),(-2376,-1300,70)),("changing room doors",(-2430,-1300,80),(-2376,-1180,60)),
# 64 on: the user's notes of 2026-12-15
("way in from the street",(-1775,-7430,130),(-1760,-5600,90)),("reception",(-1130,-5230,96),(-1215,-5500,70)),("reception hallway",(-1213,-5190,96),(-1213,-4400,90)),("infirmary",(-1140,-4390,96),(-960,-4640,60)),("covered walk from reception",(-1283,-3230,90),(-1283,-4300,90)),("steps and cover by reception",(-1860,-4000,90),(-1400,-4320,80)),
("six offices corridor",(285,-5396,96),(-500,-5400,80)),("front office",(-275,-5470,96),(-375,-5690,60)),("courts foyer",(1069,2150,96),(1069,2400,80)),("courts foyer inside",(1069,2275,96),(1000,2400,70)),("field foyer steps",(-1200,2060,96),(-1346,2260,60)),("north block foyer",(2759,1470,96),(2850,1590,70)),
("classroom side door",(60,-250,90),(-32,-110,90)),("bathroom doors",(1330,1320,96),(1215,1216,90)),("library courtyard end",(660,820,90),(260,1180,60)),("home economics pantry",(3600,-3520,96),(3860,-3480,70)),("street steps",(3850,-4000,110),(3696,-3712,70)),("sports offices",(-2500,-1010,70),(-2680,-1140,40)),("west classroom field doors",(-3250,-2750,90),(-2915,-2900,60)),("deck without poles",(1100,-1750,100),(400,-1300,130)),
# 84 on: breakable glass and working doors (2026-12-15)
("courtyard plain wall",(420,-300,96),(-32,-300,100)),("closed classroom door",(70,-129,96),(-35,-129,88)),("foyer doors open",(1069,2110,96),(1069,2300,90)),("library deck doors",(256,-1520,96),(256,-1300,90)),("hall doors",(-1000,-256,100),(-1190,-256,90)),("six offices doors",(285,-5420,96),(-300,-5440,80)),
# 90 on: close-ups of the white door leaves
("white door inside",(-2826,-3168,62),(-2911,-3186,54)),("white door outside",(-3000,-3200,62),(-2911,-3186,54)),("inner door close",(-91,36,92),(-91,-46,80)),("glazed double doors closed",(4112,640,96),(4007,640,82)),
# 94 on: notes 96 to 99 (2026-12-16)
("reception ramp from the path",(-1900,-5640,120),(-1600,-5280,50)),("reception ramp top",(-1760,-5130,110),(-1560,-5290,50)),("reception foyer west doors",(-1040,-5290,96),(-1500,-5280,80)),("path ends at the ramp",(-1745,-4900,130),(-1745,-5500,10)),
("court block porch",(2440,-170,110),(2720,132,60)),("court block foyer",(2759,272,96),(2759,140,80)),("court block classroom",(2090,600,96),(2500,330,60)),("court block office",(3610,170,96),(3400,250,60)),("court block second office",(3610,650,96),(3400,460,60)),("picnic table removed",(2236,960,110),(2236,806,10)),("reception north end without the west cover",(-1860,-4000,90),(-1400,-4320,80)),
# 105 on: notes 100 to 117 (2026-12-17)
("pointed garden and ramp",(1990,-270,120),(2330,40,40)),("path along the court block",(3520,-170,110),(2800,40,40)),("flag",(3260,-5260,120),(3130,-5058,295)),("bus bay building east door",(5340,-3990,110),(5100,-4160,50)),("shelter plant bed",(2240,-5660,110),(2358,-5490,10)),("bus bay plant beds",(4480,-5290,130),(4600,-5510,10)),
("concrete at the steel steps",(1660,-5190,110),(1480,-5290,10)),("mirror room",(-2610,470,70),(-3340,700,90)),("covered way lights",(-1240,-1250,70),(-1900,-1250,80)),("paths to the courts",(1995,2230,120),(2030,2890,0)),("sail tied to the wall",(700,-1520,90),(1014,-1317,170)),
# 116 on: notes 118 to 123 (2026-12-17, evening)
("storage alcove and black steps",(1545,-1700,80),(1900,-2040,62)),("alcove from the walkway",(1640,-1850,80),(1960,-1835,70)),("passage beside the red porch",(1620,-1640,80),(2010,-1690,72)),("along the white wall",(1640,-1800,80),(1700,-2800,70)),("sloped roofs by the hall",(-330,-2240,82),(-1184,-1560,130)),("site map board",(1905,-5800,86),(1640,-5200,82)),("staff room gable end",(1760,-5760,90),(1380,-5480,110)),("library deck corner posts",(520,-1640,100),(130,-1420,90)),("rounded planter",(1980,-420,130),(2230,-80,20))]
out=sys.argv[1]; a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else len(SHOTS); os.makedirs(out,exist_ok=True); PORT=29010; W,H=1600,900
if "cs2.exe" in subprocess.run(["tasklist"],capture_output=True,text=True).stdout: sys.exit("CS2 is already running: close it first")
import glob, shutil
VID=[(f,open(f,"rb").read()) for f in glob.glob("C:/Program Files (x86)/Steam/userdata/*/730/local/cfg/cs2_video*.txt")]   # CS2 saves our window size as the user's own setting: put it back afterwards
open(f"{CS}/game/csgo/console.log","w").close()   # an old log would look like a finished load
p=subprocess.Popen([f"{CS}/game/bin/win64/cs2.exe","-tools","-addon",ADDON,"-insecure","-novid","-windowed","-noborder","-w",str(W),"-h",str(H),"-x","0","-y","0","-condebug","-netconport",str(PORT),"+sv_cheats","1"],cwd=f"{CS}/game/bin/win64"); s=None
def recv(t=.6):
    s.settimeout(t); d=b""
    try:
        while True:
            x=s.recv(65536)
            if not x: break
            d+=x
    except (socket.timeout,OSError): pass
    return d.decode("utf8","replace")
def wins():   # visible windows of our CS2: [(handle, title)]
    U=ctypes.windll.user32; o=[]
    def f(h,_):
        g=ctypes.c_ulong(); U.GetWindowThreadProcessId(h,ctypes.byref(g))
        if g.value==p.pid and U.IsWindowVisible(h): b=ctypes.create_unicode_buffer(200); U.GetWindowTextW(h,b,200); o.append((h,b.value))
        return True
    U.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)(f),0); return o
def game_front():   # minimise the tool windows, raise the game
    U=ctypes.windll.user32; w=wins(); print(w)
    for h,n in w:
        if "Counter-Strike" not in n: U.ShowWindow(ctypes.c_void_p(h),6)
    for h,n in w:
        if "Counter-Strike" in n: U.ShowWindow(ctypes.c_void_p(h),9); U.keybd_event(0x12,0,0,0); U.keybd_event(0x12,0,2,0); U.SetForegroundWindow(ctypes.c_void_p(h))
def front():   # only grab while our CS2 is the front window
    g=ctypes.c_ulong()
    for k in range(20):
        ctypes.windll.user32.GetWindowThreadProcessId(ctypes.windll.user32.GetForegroundWindow(),ctypes.byref(g))
        if g.value==p.pid: return
        time.sleep(1)
    sys.exit("CS2 is not the front window")
cmd=lambda c,t=.25:(s.sendall((c+"\n").encode()),recv(t))[1]
try:
    for k in range(90):
        time.sleep(2)
        try: s=socket.create_connection(("127.0.0.1",PORT),2); break
        except OSError: pass
        if p.poll() is not None: sys.exit(f"CS2 closed early, exit {p.returncode}")
    if s is None: sys.exit("no console connection")
    print("connected after",k*2,"s"); log=""; t0=time.time()
    CL=f"{CS}/game/csgo/console.log"; tail=lambda:open(CL,encoding="utf8",errors="replace").read(); n0=0; sent=0; ok=False
    while time.time()-t0<300:
        recv(1); L=tail()
        if not sent and "CSGO_GAME_UI_STATE_MAINMENU" in L or not sent and time.time()-t0>35 or sent and time.time()-sent>90: n0=len(L); cmd(f"map_workshop {ADDON} the_school"); sent=time.time()   # plain "map" does not see addon maps
        if sent and ("SIGNONSTATE_FULL" in L[n0:] or "Host activate: Loading (the_school)" in L[n0:]): ok=True; break
    print(tail()[n0:][-1200:] if not ok else f"map loaded after {time.time()-t0:.0f} s")
    if not ok: sys.exit("map did not load")
    game_front(); time.sleep(25); ImageGrab.grab((0,0,W,H)).save(f"{out}/loaded.png"); game_front()
    for c in("sv_cheats 1","mp_warmup_end","mp_freezetime 0","mp_roundtime 60","mp_ignore_round_win_conditions 1","bot_kick","jointeam 3 1"): print(c,cmd(c,.6)[-160:].strip())
    time.sleep(5)
    for c in(*(() if os.environ.get("KEEP_HUD") else ("cl_drawhud 0",)),"r_drawviewmodel 0","noclip","god","mp_restartgame 0",*(("cl_drawhud_force_radar 1",) if os.environ.get("KEEP_HUD") else ("cl_drawhud_force_radar -1","hidehud 8"))): cmd(c)
    time.sleep(6)   # let the "match start" banner go
    for i,(n,e,l) in list(enumerate(SHOTS))[a:b]:
        d=[l[j]-e[j] for j in range(3)]; yaw=math.degrees(math.atan2(d[1],d[0])); pit=-math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
        cmd(f"setpos_exact {e[0]} {e[1]} {e[2]-64}"); cmd(f"setang_exact {pit:.2f} {yaw:.2f} 0"); time.sleep(2.2); front(); ImageGrab.grab((0,0,W,H)).save(f"{out}/{i:02d}_{n.replace(' ','_')}.png"); print("shot",n)
    print(cmd("getpos",.5)[-200:])
finally:
    if s:
        try: cmd("crosshair 1"); cmd("quit")
        except OSError: pass
    
    try: p.wait(40)
    except subprocess.TimeoutExpired: p.terminate(); p.wait(20)
    for f,d in VID: open(f,"wb").write(d)
