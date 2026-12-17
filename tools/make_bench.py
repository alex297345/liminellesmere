"""blender -b -P make_bench.py -- out.blend     1 Blender unit = 1 Hammer unit; material names = folders in shared/textures"""
import bpy, sys, math
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='NONE'
T=r"C:/Users/alex2/tf2-mapping/shared/textures/"
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; i=m.node_tree.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(T+n+"/color.png"); m.node_tree.links.new(i.outputs[0],b.inputs["Base Color"]); return m
W,M=mat("planks"),mat("dark_metal")
def box(n,c,s,m=None,tilt=0,bevel=.35,shift=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,math.radians(tilt),0)); o=bpy.context.object; o.name=n; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if m:
        o.data.materials.append(m); uv=o.data.uv_layers.active.data
        for p in o.data.polygons:                              # box mapping: one plank of the texture per slat, grain along Y
            a=max(range(3),key=lambda k:abs(p.normal[k]))
            for l in p.loop_indices:
                v=o.data.vertices[o.data.loops[l].vertex_index].co; u,w=((v.z,v.y),(v.x,v.z),(v.x,v.y))[a]; uv[l].uv=(.25+u/24+shift/6,w/48+shift*.37)
        b=o.modifiers.new("Bevel","BEVEL"); b.width=bevel; b.segments=1
    return o
for i,x in enumerate((-.6,3.9,8.4,12.0)): box(f"seat{i}",(x-.6,0,17),(3.9 if i<3 else 2.4,82,1.5),W,shift=i)
for i,(x,z) in enumerate(((-7.4,25.5),(-8.7,30.6),(-10,35.7))): box(f"back{i}",(x,0,z),(1.4,82,4.2),W,tilt=-14,shift=i+4)
for s in(-1,1):
    y=s*30; box(f"legF{s}",(10,y,8),(2,2.5,16.2),M); box(f"legB{s}",(-4.5,y,8),(2,2.5,16.2),M); box(f"rail{s}",(3,y,15.3),(17,2.5,1.9),M); box(f"post{s}",(-9.2,y,26.4),(1.4,2.5,23),M,tilt=-14); box(f"foot{s}",(2.75,y,.5),(20,3.5,1),M)
box("col_seat",(4.5,0,17),(17,82,2)); box("col_back",(-8.9,0,30.5),(2.6,82,16),tilt=-14)
for s in(-1,1): box(f"col_leg{s}",(2.75,s*30,8),(20,3.5,16))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
