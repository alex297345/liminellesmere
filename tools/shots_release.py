"""CS2 pictures at the monitor's full size (2560x1440 here) for release notes: the first 62 school views of shots_cs2.py, the 32 street views and the 10 lighting views. No FPS counter.
   python shots_release.py outdir [first [last]]        CS2 must be closed. Files: NNN_name.png"""
import ast, ctypes, os, sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here); src=open(f"{here}/shots_cs2.py",encoding="utf8").read()
V=next(ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="SHOTS")
from shots_street import SHOTS as ST; from shots_light import SHOTS as LI
SHOTS=[(n,e,l) for n,e,l in V[:62]]+[("street "+n,e,l) for n,e,l in ST]+[("light "+n,e,l) for n,e,l in LI]
if __name__=="__main__":
    ctypes.windll.shcore.SetProcessDpiAwareness(2); u=ctypes.windll.user32; W,H=u.GetSystemMetrics(0),u.GetSystemMetrics(1)
    a=src.index("SHOTS=["); b=src.index("out=sys.argv[1]"); src=src[:a]+f"SHOTS={SHOTS!r}\n"+src[b:]
    src=src.replace("W,H=1600,900",f"W,H={W},{H}"); assert f"W,H={W},{H}" in src
    src=src.replace('"r_drawviewmodel 0",','"r_drawviewmodel 0","cl_showfps 0",'); src=src.replace("{i:02d}_{n.replace(' ','_')}","{i:03d}_{n.replace(' ','_')}"); assert "{i:03d}" in src
    exec(compile(src,"shots_cs2.py","exec"))
