"""In-game CS2 pictures from the Street View spots, 8 compass headings each, same shape and field of view as the Street View captures in reference/streetview8.
   python shots_street.py outdir        (runs shots_cs2.py with its own view list; CS2 must be closed)
   Compass heading h looks along map (-sin h, -cos h). Spots: Street View panoramas of July 2023 (ids in reference/streetview8/README.md)."""
import math, os, re, sys
SPOTS={"A":(-3220,-7630,128),"B":(-743,-7630,128),"C":(1123,-7630,128),"D":(2987,-7630,128)}   # measured from the sign wall (A) and the front path (C); B and D follow from the panoramas' longitudes at 61 units a metre. The car drove in the north lane
SHOTS=[(f"{k}_{h:03d}",e,(e[0]-1000*math.sin(math.radians(h)),e[1]-1000*math.cos(math.radians(h)),e[2])) for k,e in SPOTS.items() for h in range(0,360,45)]
if __name__=="__main__":
    here=os.path.dirname(os.path.abspath(__file__)); src=open(f"{here}/shots_cs2.py",encoding="utf8").read()
    a=src.index("SHOTS=["); b=src.index("out=sys.argv[1]"); src=src[:a]+f"SHOTS={SHOTS!r}\n"+src[b:]
    src=src.replace("W,H=1600,900","W,H=1600,712"); assert "W,H=1600,712" in src
    src=src.replace('"r_drawviewmodel 0",','"r_drawviewmodel 0","fov_cs_debug 91.3",'); assert "fov_cs_debug" in src   # 75 degrees top to bottom, as Street View's "75y"
    src=src.replace("{i:02d}_{n.replace(' ','_')}","{n}")
    sys.path.insert(0,here); exec(compile(src,"shots_cs2.py","exec"))
