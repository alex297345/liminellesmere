"""blender -b -P mapview.py -- map.vmap outdir    straight-down pictures for the notes page: roofs.png, inside.png (roofs and trees lifted off). North (low y) ... the street is at the top, +x is left; 3 units per pixel"""
import sys; ARG=sys.argv[sys.argv.index("--")+1:]; src=open(r"C:/Users/alex2/tf2-mapping/tools/preview.py",encoding="utf8").read(); sys.argv=["x","--",ARG[0],"none","none"]; exec(compile(src[:src.index("VS=json.load(open(vj))")],"preview","exec"))
X0,X1,Y0,Y1,U=-3700,5700,-7700,5300,3.0
c.data.type="ORTHO"; c.location=((X0+X1)/2,(Y0+Y1)/2,6000); c.rotation_euler=(0,0,math.pi); c.data.sensor_fit="VERTICAL"; c.data.ortho_scale=Y1-Y0; S.render.resolution_x,S.render.resolution_y=int((X1-X0)/U),int((Y1-Y0)/U); S.cycles.samples=32; S.view_settings.exposure=.35
bpy.context.view_layer.update()
if "inside" not in ARG: S.render.filepath=ARG[1]+"/roofs.png"; bpy.ops.render.render(write_still=True); print("view roofs")
for o in S.objects:
    if o.type!="MESH": continue
    z=[(o.matrix_world@Vector(p)).z for p in o.bound_box]; mt=[m.name for m in o.data.materials if m]
    if min(z)>=125 or (not o.name.startswith("m") and max(z)>190) or (max(z)>165 and any(m.startswith(("sprig","timber_grey.","timber_brown")) for m in mt) and not o.name.startswith("m")): o.hide_render=True
w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.1
S.render.filepath=ARG[1]+"/inside.png"; bpy.ops.render.render(write_still=True); print("view inside")
