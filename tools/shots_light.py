"""CS2 pictures of big, evenly lit surfaces, to judge the baked lighting (mottling).   python shots_light.py outdir        CS2 must be closed."""
import os, sys
SHOTS=[("hall_ceiling",(-1900,-400,90),(-2300,200,420)),("hall",(-1700,-1000,90),(-2400,600,100)),("library_ceiling",(400,-1050,98),(900,-1000,200)),("office_ceiling",(2500,-4700,92),(2200,-4500,180)),("classroom_wall",(2230,1462,92),(2640,1800,120)),
       ("computer_room",(840,2300,92),(360,2700,110)),("front_court_wall",(240,-4980,90),(-200,-4300,120)),("courts",(400,3300,110),(2600,4600,30)),("covered_walk",(1640,-2300,80),(1660,-3100,150)),("outside_wall",(1700,-5460,84),(2400,-5000,120))]
if __name__=="__main__":
    here=os.path.dirname(os.path.abspath(__file__)); src=open(f"{here}/shots_cs2.py",encoding="utf8").read()
    a=src.index("SHOTS=["); b=src.index("out=sys.argv[1]"); src=src[:a]+f"SHOTS={SHOTS!r}\n"+src[b:]; src=src.replace("{i:02d}_{n.replace(' ','_')}","{n}")
    sys.path.insert(0,here); exec(compile(src,"shots_cs2.py","exec"))
