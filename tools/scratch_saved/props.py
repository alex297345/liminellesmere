import bpy,sys,math; from mathutils import Vector
R="C:/Users/alex2/tf2-mapping/shared/props/"; L=sys.argv[sys.argv.index("--")+2:]; out=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; x=0
for n in L:
    with bpy.data.libraries.load(R+n+".blend") as (a,b): b.objects=[o for o in a.objects if not o.lower().startswith("col")]
    P=[o.matrix_world@v.co for o in b.objects if o and o.type=="MESH" for v in o.data.vertices]; w=max(p.y for p in P)-min(p.y for p in P); x+=w/2+12
    for o in b.objects:
        if o: S.collection.objects.link(o); o.location.y+=x
    x+=w/2+12
l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); l.data.energy=3; l.rotation_euler=(Vector((-.8,.4,-.6))).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(l)
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.6,.75,1,1)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(c); S.camera=c; c.data.type="ORTHO"; c.data.ortho_scale=x; c.data.clip_end=9000; c.location=(2000,x/2,x/14+420); c.rotation_euler=(Vector((0,x/2,90))-c.location).to_track_quat("-Z","Y").to_euler()
S.render.engine="CYCLES"; S.cycles.samples=24; S.render.resolution_x=1900; S.render.resolution_y=700; S.render.filepath=out; bpy.ops.render.render(write_still=True)
