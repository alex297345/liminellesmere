"""blender -b -P preview.py -- map.vmap views.json outdir    textured previews straight from the CS2 map file"""
import bpy, sys, json, math, os, re; sys.path.insert(0,r"C:/Users/alex2/tf2-mapping/tools"); import numpy as np; from mathutils import Vector, Euler; from vmapgeo import load, walk, mesh, cls
src,vj,out=sys.argv[sys.argv.index("--")+1:][:3]; R="C:/Users/alex2/tf2-mapping/shared/"; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; mats={}
COL=[("sky",None),("trigger",None),("wild_grass|grass",(.12,.2,.05)),("carpet001",(.16,.17,.2)),("carpet03",(.2,.2,.24)),("siding",(.72,.66,.55)),("wood|plank",(.3,.2,.12)),("roof|corrug|yellow",(.5,.47,.42)),("concrete|sidewalk|cement|cobble",(.36,.35,.33)),("metal",(.4,.4,.4)),("plaster|shop_front|white|reflect",(.75,.72,.64)),("dirt",(.2,.15,.1)),(".",(.5,.5,.48))]
def mat(n):
    if n not in mats:
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=.85; k=re.match(r"materials/shared/(\w+?)(?:_prop)?\.vmat",n)       # x_prop.vmat: the cut-out version of texture x
        if k and k[1].startswith("decal_"): b.inputs["Alpha"].default_value=0; m.blend_method="BLEND" if hasattr(m,"blend_method") else None; mats[n]=m; return m       # dirt overlays (school_21_look.py) would be solid rectangles here: leave them invisible
        if k:
            for f,i in(("color","Base Color"),("rough","Roughness")):
                t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(R+f"textures/{k[1]}/{f}.png"); t.image.colorspace_settings.name="sRGB" if f=="color" else "Non-Color"; m.node_tree.links.new(t.outputs[0],b.inputs[i])
            t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(R+f"textures/{k[1]}/normal.png"); t.image.colorspace_settings.name="Non-Color"; q=m.node_tree.nodes.new("ShaderNodeNormalMap"); m.node_tree.links.new(t.outputs[0],q.inputs[1]); m.node_tree.links.new(q.outputs[0],b.inputs["Normal"])
            J=json.load(open(R+f"textures/{k[1]}/texture.json")) if os.path.exists(R+f"textures/{k[1]}/texture.json") else {}
            if J.get("opacity"): b.inputs["Alpha"].default_value=J["opacity"]
        else: b.inputs["Base Color"].default_value=(*next(c for r,c in COL if re.search(r,n)) ,1)
        mats[n]=m
    return mats[n]
els=load(src); W=next(e for e in els if e.type=="CMapWorld"); col=S.collection; lib={}
def prop(n):
    if n not in lib:
        with bpy.data.libraries.load(R+f"props/{n}.blend") as (a,b): b.objects=[o for o in a.objects if not o.lower().startswith("col")]
        lib[n]=[o for o in b.objects if o]
    for o in lib[n]:                                             # leaf cards are doubled (front and back), which the ray tracer draws as black patches: keep one side
        if any(m and m.name.startswith("sprig") for m in o.data.materials) and not o.data.get("one"):
            import bmesh; d=o.data; d["one"]=1; N=[q.vector.copy() for q in d.corner_normals]; bm=bmesh.new(); bm.from_mesh(d); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index%2],context="FACES_ONLY"); bm.to_mesh(d); bm.free(); d.normals_split_custom_set([N[i*8+j] for i in range(len(d.polygons)) for j in range(4)])
    for o in lib[n]:                                             # see-through materials
        for m in o.data.materials:
            p=R+f"textures/{m.name.split('.')[0]}/alpha.png"
            if os.path.exists(p) and not m.get("al"): m["al"]=1; t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(p); t.image.colorspace_settings.name="Non-Color"; m.node_tree.links.new(t.outputs[0],m.node_tree.nodes["Principled BSDF"].inputs["Alpha"])
    for o in lib[n]:                                             # glass
        for m in o.data.materials:
            j=R+f"textures/{m.name.split('.')[0]}/texture.json"
            if not m.get("op") and os.path.exists(j): m["op"]=1; q=json.load(open(j)).get("opacity"); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=q if q else m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value
    return lib[n]
tree=None; PMAP=json.load(open(R+"prop_map.json"))
for m,ps in walk(W):
    if m.type=="CMapMesh" and not any("toolslightmapres" in x or "toolstrigger" in x or "/decal_" in x for x in m["meshData"]["materials"]) and not any(cls(q).startswith("func_") for q in ps):
        md=m["meshData"]; v,fs=mesh(m); fs2=[(l,x,k) for k,(l,x) in enumerate(fs) if next(c for r,c in COL if re.search(r,x)) is not None or "shared" in x]
        if not fs2: continue
        me=bpy.data.meshes.new("m"); me.from_pydata(v.tolist(),[],[l for l,_,_ in fs2]); u=sorted({x for _,x,_ in fs2}); [me.materials.append(mat(x)) for x in u]; T=next(s["data"] for s in md["faceVertexData"]["streams"] if s["semanticName"]=="texcoord"); L=me.uv_layers.new(name="UV").data; i=0
        for p,(l,x,k) in zip(me.polygons,fs2):
            p.material_index=u.index(x); e=md["faceEdgeIndices"][k]
            for _ in l: t=T[md["edgeVertexDataIndices"][e]]; L[i].uv=(t[0],1-t[1]); i+=1; e=md["edgeNextIndices"][e]
        col.objects.link(bpy.data.objects.new("m",me))
    elif cls(m).startswith("prop_"):
        n=m["entity_properties"]["model"]; s=re.match(r"models/shared/(\w+)\.vmdl",n); a=list(m["angles"]); sc=float(m["scales"][0])
        if not s and n in PMAP and (PMAP[n]["tf2"] or "").startswith("models/shared/") and "davidii" not in n and "viburnum" not in n: s=re.match(r"models/shared/(\w+)\.mdl",PMAP[n]["tf2"]); a[1]+=PMAP[n]["yaw"]; tc=str(m["entity_properties"].get("rendercolor") or "255 255 255").split()[:3]; s=re.match(r"models/shared/(\w+)\.mdl","models/shared/cushion_%s.mdl"%("gold" if int(tc[2])<100 else "sky")) if "cushion_floor" in s[1] and tc!=["255"]*3 else s; sc=sum(m["scales"])/3
        E=Euler((math.radians(a[2]),math.radians(a[0]),math.radians(a[1]))).to_matrix().to_4x4()
        from mathutils import Matrix
        M=Matrix.Translation(m["origin"])@E@Matrix.Scale(sc,4)
        if s:
            for o in prop(s[1]): c=o.copy(); c.matrix_world=M@o.matrix_world; col.objects.link(c)
        elif "tree" in n:
            if tree is None:
                import random; random.seed(2); vs,fc=[],[]
                for _ in range(1500):
                    d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*(random.random()**.4); c=Vector((d.x*62,d.y*62,150+d.z*58)); a1=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*9; b1=a1.orthogonal().normalized()*6; k=len(vs); vs+=[c-a1,c+b1,c+a1,c-b1]; fc.append((k,k+1,k+2,k+3))
                tree=bpy.data.meshes.new("t"); tree.from_pydata(vs,[],fc); g=bpy.data.materials.new("leaf"); g.use_nodes=True; g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.09,.16,.03,1); tree.materials.append(g)
            o=bpy.data.objects.new("t",tree); o.location=m["origin"]; col.objects.link(o); bpy.ops.mesh.primitive_cylinder_add(radius=4,depth=110,location=Vector(m["origin"])+Vector((0,0,55))); bpy.context.object.data.materials.append(mat("wood_trunk"))
l=bpy.data.objects.new("sun",bpy.data.lights.new("sun","SUN")); l.data.energy=2.7; l.data.angle=.01; l.data.color=(1,.95,.86); l.rotation_euler=(Vector((-.75,-.42,-.72))).to_track_quat("-Z","Y").to_euler(); col.objects.link(l)
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.3,.5,.85,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
c=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); col.objects.link(c); S.camera=c; c.data.clip_end=30000; c.data.clip_start=2; S.render.engine="CYCLES"; S.cycles.samples=int(os.environ.get("PREVIEW_SAMPLES",24)); S.render.use_persistent_data=True; S.cycles.use_denoising=True; S.cycles.transparent_max_bounces=32; S.render.resolution_x,S.render.resolution_y=map(int,os.environ.get("PREVIEW_SIZE","480,768").split(",")); S.view_settings.view_transform="AgX"; S.view_settings.exposure=.35
try:
    p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; S.cycles.device="GPU"
except Exception as e: print("cpu",e)
VS=json.load(open(vj)) if vj!="none" else []
for m,_ in walk(W):                                              # room lights near the cameras
    if cls(m)=="light_rect" and any(sum((a-b)**2 for a,b in zip(m["origin"],v["at"]))<1100**2 for v in VS): d=bpy.data.lights.new("room","POINT"); d.energy=9e5; d.color=(1,.95,.87); d.shadow_soft_size=26; o=bpy.data.objects.new("room",d); o.location=m["origin"]; col.objects.link(o)
for v in VS:
    S.view_settings.exposure=v.get("exposure",.35); c.location=v["at"]; c.rotation_euler=(Vector(v["look"])-c.location).to_track_quat("-Z","Y").to_euler(); c.data.sensor_fit="VERTICAL"; c.data.angle=math.radians(v.get("fov",68)); S.render.filepath=f"{out}/{v['name']}.png"; bpy.ops.render.render(write_still=True); print("view",v["name"])
