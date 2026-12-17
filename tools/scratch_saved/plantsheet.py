"""blender -b -P plantsheet.py -- out.png name name ...   renders props side by side in daylight"""
import bpy,sys,math; out,*N=sys.argv[sys.argv.index("--")+1:]; R="C:/Users/alex2/tf2-mapping/shared/"; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; x=0; H=0
for n in N:
    with bpy.data.libraries.load(R+f"props/{n}.blend") as (a,b): b.objects=[o for o in a.objects if not o.startswith("col")]
    O=[o for o in b.objects if o]; X=[v[0] for o in O for v in o.bound_box]; w=max(X)-min(X); x+=w/2
    for o in O: s.collection.objects.link(o); o.location.x+=x-(max(X)+min(X))/2; H=max(H,max(v[2] for v in o.bound_box))
    x+=w/2+30
import bmesh
for me in bpy.data.meshes:                        # doubled (two-sided) sprig cards confuse the ray tracer: keep one side
    if any(m and m.name.startswith("sprig") for m in me.materials): N=[v.vector.copy() for v in me.corner_normals]; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index%2],context="FACES_ONLY"); bm.to_mesh(me); me.normals_split_custom_set([N[i*8+j] for i in range(len(me.polygons)) for j in range(4)])
for m in bpy.data.materials:
    n=m.name.split(".")[0]; import os
    p=R+f"textures/{n}/alpha.png"; t=m.node_tree; bs=t.nodes.get("Principled BSDF")
    if bs: bs.inputs["Roughness"].default_value=.8
    if bs and os.path.exists(p): i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(p); i.image.colorspace_settings.name="Non-Color"; t.links.new(i.outputs[0],bs.inputs["Alpha"])
bpy.ops.mesh.primitive_plane_add(size=9000); g=bpy.data.materials.new("g"); g.use_nodes=True; g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.07,.11,.03,1); bpy.context.object.data.materials.append(g)
w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.45,.6,.85,1)
l=bpy.data.lights.new("s","SUN"); l.energy=4; l.angle=.02; o=bpy.data.objects.new("s",l); o.rotation_euler=(math.radians(40),math.radians(20),0); s.collection.objects.link(o)
c=bpy.data.cameras.new("c"); c.clip_end=20000; c.lens=30; o=bpy.data.objects.new("c",c); s.collection.objects.link(o); s.camera=o; d=max(x/1.1,H*2.1); o.location=(x/2,-d,H*.45); o.rotation_euler=(math.radians(90),0,0)
s.render.engine="CYCLES"; s.cycles.samples=24; s.cycles.transparent_max_bounces=48; s.cycles.use_denoising=False; s.render.resolution_x,s.render.resolution_y=1600,800; s.view_settings.view_transform="Standard"; s.render.filepath=out; bpy.ops.render.render(write_still=True)
