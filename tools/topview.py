"""blender -b -P topview.py -- map.vmap out.png   straight-down view matching the aerial mosaic (north up)"""
import sys; ARG=sys.argv[sys.argv.index("--")+1:]; src=open(r"C:/Users/alex2/tf2-mapping/tools/preview.py").read(); sys.argv=["x","--",ARG[0],"none","none"]; exec(compile(src[:src.index("VS=json.load(open(vj))")],"preview","exec"))
for o in list(S.objects):
    if o.name.startswith("m") and o.type=="MESH" and False: pass
c.data.type="ORTHO"; X0,Y0,W0,H0=150,1000,1250,1290; U=5.83; cx,cy=X0+W0/2,Y0+H0/2; c.location=(437.5-(cx-1072)*U,194+(cy-1371)*U,4000); c.rotation_euler=(0,0,math.pi); c.data.sensor_fit="HORIZONTAL"; c.data.ortho_scale=H0*U; c.data.sensor_fit="VERTICAL"; S.render.resolution_x,S.render.resolution_y=W0,H0; S.cycles.samples=24; S.render.filepath=ARG[1]; bpy.ops.render.render(write_still=True); print("view top")
