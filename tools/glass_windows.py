"""Clear breakable windows the way Valve's CS2 example does them (content/csgo/workshop/content_examples/breakable_glass/breakable_glass_01.vmdl,
copied to shared/breakable_window_template.vmdl): a box of glass that breaks at one hit into Voronoi pieces which fall and fade.
window_model(w,h) -> model path; compile_all() compiles the models made since the last call. The window faces +X, centred on its origin."""
import os, re
from paths import *
T=open(os.path.join(ROOT,"shared","breakable_window_template.vmdl"),encoding="utf8").read()
OUT=f"{CS_CONTENT}/models/shared/glasswin"; made=[]
GLASS={"valve":("workshop/content_examples/breakable_glass/breakable_glass_01.vmat","workshop/content_examples/breakable_glass/breakable_glass_01_broken.vmat"),
       "clear":("materials/shared/glass_clear.vmat","materials/shared/glass_shatter_clear.vmat")}           # (intact glass, falling pieces); pieces need a material with break expressions
STYLE="clear"
def window_model(w,h,style=None):
    style=style or STYLE; w,h=max(4,round(w)),max(4,round(h)); n=f"glasswin_{w}x{h}"+("" if style=="clear" else "_"+style); p=f"{OUT}/{n}.vmdl"
    sx,sz=w/40.,h/76.; pts=int(min(96,max(24,64*w*h/3040)))
    t=T
    rep=[("box_dimensions = [ 0.75, 40.0, 76.0 ]",f"box_dimensions = [ 0.75, {w:.1f}, {h:.1f} ]"),
         ("box_dimensions = [ 0.0, 40.0, 76.0 ]",f"box_dimensions = [ 0.0, {w:.1f}, {h:.1f} ]"),
         ("box_dimensions = [ 10.0, 39.094025, 74.56868 ]",f"box_dimensions = [ 10.0, {w-1:.1f}, {h-1.5:.1f} ]"),
         ("position = [ 0.0, -20.293474, -38.544853 ]",f"position = [ 0.0, {-w/2-.3:.2f}, {-h/2-.5:.2f} ]"),
         ("num_points = 64",f"num_points = {pts}"),
         ("box_dimensions = [ 0.0, 79.223099, 101.19754 ]",f"box_dimensions = [ 0.0, {79.223*sx:.2f}, {101.198*sz:.2f} ]"),
         ("position = [ -8.719345, 19.880798, -12.568283 ]",f"position = [ -8.72, {19.88*sx:.2f}, {-12.57*sz:.2f} ]"),
         ("box_dimensions = [ 0.0, 77.138657, 101.19754 ]",f"box_dimensions = [ 0.0, {77.139*sx:.2f}, {101.198*sz:.2f} ]"),
         ("position = [ -14.123287, 18.838581, -12.568283 ]",f"position = [ -14.12, {18.84*sx:.2f}, {-12.57*sz:.2f} ]")]
    rep+=[('material_name = "workshop/content_examples/breakable_glass/breakable_glass_01_broken.vmat"',f'material_name = "{GLASS[style][1]}"'),
          ('material_name = "workshop/content_examples/breakable_glass/breakable_glass_01.vmat"',f'material_name = "{GLASS[style][0]}"')]
    for a,b in rep:
        assert t.count(a)==1,a; t=t.replace(a,b)
    os.makedirs(OUT,exist_ok=True)
    if not os.path.exists(p) or open(p,encoding="utf8").read()!=t: open(p,"w",encoding="utf8",newline="\n").write(t); made.append(p)
    return f"models/shared/glasswin/{n}.vmdl"
def compile_all():
    if not made: return 0,""
    from build_textures import compile_cs2
    rc,log=compile_cs2(list(made)); bad=[l for l in log.splitlines() if "ERROR" in l.upper() and "0 failed" not in l]
    print("glass window models compiled:",len(made),"exit",rc,*bad[:5],sep="\n  " if bad else " "); made.clear(); return rc,log
