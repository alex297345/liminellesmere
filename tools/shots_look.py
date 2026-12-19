"""CS2 pictures for the look trial (docs/photoreal_todo.md): the 32 Street View views of shots_street.py plus close-ups of the new surfaces and overlays, and two indoor views for the exposure.
   python shots_look.py outdir [first [last]]        CS2 must be closed."""
import math, os, sys; from shots_street import SHOTS as S32
EXTRA=[("x_overlay_test",(-740,-7250,170),(-740,-7440,0)),("x_road_close",(300,-7700,70),(900,-7400,0)),("x_gutter",(1500,-7230,60),(2100,-7180,0)),("x_lawn_leaves",(700,-6880,90),(1100,-6300,0)),("x_carpark",(-2500,-6900,110),(-2232,-6000,10)),
       ("x_paddock",(900,-7900,110),(300,-9800,0)),("x_far_east",(-3600,-7600,110),(-9000,-8200,60)),("x_along_road",(3800,-7450,100),(-2000,-7650,70)),("x_sky",(700,-7500,100),(-300,-8500,700)),("x_indoor_library",(-470,-860,98),(300,-1200,70)),("x_indoor_office",(2690,-4940,92),(2200,-4600,66)),("x_front_court",(240,-4980,90),(520,-3900,70)),
       ("x_gutter_a",(3744,1100,100),(3979,1500,170)),("x_gutter_b",(2839,1100,96),(2600,1415,170)),("x_gutter_c",(1068,1995,96),(1300,2230,170)),("x_gutter_d",(-670,-5300,96),(-911,-4900,170)),("x_computer_room",(840,2300,92),(360,2700,74)),("x_field",(-300,3700,100),(-3000,6000,40)),("x_sway1",(700,-6880,90),(900,-6300,200)),("x_sway2",(700,-6880,90),(900,-6300,200))]       # the same view twice: any difference between them is movement (leaves, particles)
SHOTS=S32+EXTRA
if __name__=="__main__":
    here=os.path.dirname(os.path.abspath(__file__)); src=open(f"{here}/shots_cs2.py",encoding="utf8").read()
    a=src.index("SHOTS=["); b=src.index("out=sys.argv[1]"); src=src[:a]+f"SHOTS={SHOTS!r}\n"+src[b:]
    src=src.replace("W,H=1600,900","W,H=1600,712"); assert "W,H=1600,712" in src
    src=src.replace('"r_drawviewmodel 0",','"r_drawviewmodel 0","fov_cs_debug 91.3",'); assert "fov_cs_debug" in src
    src=src.replace("{i:02d}_{n.replace(' ','_')}","{n}")
    sys.path.insert(0,here); exec(compile(src,"shots_cs2.py","exec"))
