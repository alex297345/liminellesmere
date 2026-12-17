p="shots_cs2.py"; t=open(p,encoding="utf8").read()
def r(a,b):
    global t
    assert t.count(a)==1,a[:50]; t=t.replace(a,b)
r(',"+map","the_school"]',']')
r('import json, math,','import ctypes, json, math,')
a=t.index('    while time.time()-t0<240:'); b=t.index('    for c in("sv_cheats 1"')
t=t[:a]+'''    CL=f"{CS}/game/csgo/console.log"; tail=lambda:open(CL,encoding="utf8",errors="replace").read(); n0=0; sent=0; ok=False
    while time.time()-t0<300:
        recv(1); L=tail()
        if not sent and "CSGO_GAME_UI_STATE_MAINMENU" in L or not sent and time.time()-t0>35: n0=len(L); cmd(f"map_workshop {ADDON} the_school"); sent=time.time()   # plain "map" does not see addon maps
        if sent and "SIGNONSTATE_FULL" in L[n0:]: ok=True; break
    print(tail()[n0:][-1200:] if not ok else f"map loaded after {time.time()-t0:.0f} s")
    if not ok: sys.exit("map did not load")
    time.sleep(12)
'''+t[b:]
r('ImageGrab.grab((0,0,W,H))','front(); ImageGrab.grab((0,0,W,H))')
r('cmd=lambda c,t=.25','''def front():   # only grab while our CS2 is the front window
    g=ctypes.c_ulong()
    for k in range(20):
        ctypes.windll.user32.GetWindowThreadProcessId(ctypes.windll.user32.GetForegroundWindow(),ctypes.byref(g))
        if g.value==p.pid: return
        time.sleep(1)
    sys.exit("CS2 is not the front window")
cmd=lambda c,t=.25''')
open(p,"w",encoding="utf8").write(t)
