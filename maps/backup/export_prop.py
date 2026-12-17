"""blender -b prop.blend -P export_prop.py -- outdir name    writes <name>.fbx, <name>_phys.fbx, <name>.smd, <name>_phys.smd, <name>.json"""
import bpy, sys, json, os; out,name=sys.argv[sys.argv.index("--")+1:][:2]; os.makedirs(out,exist_ok=True)
dg=bpy.context.evaluated_depsgraph_get(); ren,col=[],[]
for o in list(bpy.context.scene.objects):
    if o.type!="MESH" or o.hide_render: continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); me.transform(o.matrix_world)
    if o.matrix_world.determinant()<0: me.flip_normals()
    (col if o.name.lower().startswith("col") else ren).append((o.name,me))
def smd(ms,path,phys):
    f=open(path,"w",newline="\n"); f.write('version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\ntriangles\n'); V=[]
    for q,(n,me) in enumerate(ms):
        me.calc_loop_triangles(); uv=me.uv_layers.active.data if me.uv_layers.active else None
        if phys:                     # pull each piece in by its own hair's breadth: pieces that share a corner are welded into one lump by studiomdl
            cs=[v.co.copy() for v in me.vertices]; mid=sum(cs,cs[0]*0)/len(cs); e=.03+.01*(q%5)
            sh={i:mid+(c-mid)-type(c)([e*((x>0)-(x<0)) for x in (c-mid)]) for i,c in enumerate(cs)}
        for t in me.loop_triangles:
            f.write(("phys" if phys else me.materials[t.material_index].name.split(".")[0])+"\n")
            for k in range(3):
                c=sh[t.vertices[k]] if phys else me.vertices[t.vertices[k]].co; nn=me.vertices[t.vertices[k]].normal if phys else me.corner_normals[t.loops[k]].vector; u=uv[t.loops[k]].uv if uv else(0,0); V.append(tuple(c))
                f.write("0 %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f\n"%(*c,*nn,*u))
    f.write("end\n"); return V
def fbx(ms,path):
    bpy.ops.object.select_all(action="DESELECT"); made=[]
    from mathutils import Matrix                       # CS2 turns FBX files +90 deg on import, so pre-turn -90
    for n,me in ms: me.transform(Matrix.Rotation(-1.5707963267948966,4,"Z")); o=bpy.data.objects.new("x_"+n,me); bpy.context.scene.collection.objects.link(o); o.select_set(True); made.append(o)
    bpy.context.view_layer.objects.active=made[0]
    bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={"MESH"},axis_forward="-Y",axis_up="Z",global_scale=.01,apply_unit_scale=False,mesh_smooth_type="FACE",bake_anim=False,path_mode="STRIP")
    for o in made: bpy.data.objects.remove(o)
    for n,me in ms: me.transform(Matrix.Rotation(1.5707963267948966,4,"Z"))
V=smd(ren,f"{out}/{name}.smd",False); fbx(ren,f"{out}/{name}.fbx")
if col: smd(col,f"{out}/{name}_phys.smd",True); fbx(col,f"{out}/{name}_phys.fbx")
json.dump(dict(min=[min(v[i] for v in V) for i in range(3)],max=[max(v[i] for v in V) for i in range(3)],mean=[sum(v[i] for v in V)/len(V) for i in range(3)],tris=len(V)//3,hulls=len(col),hull_centres=[[(min(v.co[k] for v in me.vertices)+max(v.co[k] for v in me.vertices))/2 for k in range(3)] for _,me in col],materials=sorted({m.name.split(".")[0] for _,me in ren for m in me.materials})),open(f"{out}/{name}.json","w"))
