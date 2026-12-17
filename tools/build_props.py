"""shared/props/*.blend -> CS2 models/shared/*.vmdl and TF2 models/shared/*.mdl, then checks size, facing and collision"""
import glob, io, json, os, shutil, struct, subprocess; from paths import *; from build_textures import compile_cs2, w
HDR="<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc36:version{972dada4-b828-45a4-bb93-7795cf0585da} -->\n"
def vmdl(n,i,sp):
    F='import_filter = { exclude_by_default = false exception_list = [ ] }'
    rem="".join('{ from = "%s.vmat" to = "materials/shared/%s_prop.vmat" },\n'%(m,m) for m in i["materials"])
    if i["hulls"]: phys='{ _class = "PhysicsHullFile" name = "collision" parent_bone = "" surface_prop = "%s" collision_prop = "default" recenter_on_parent_bone = false offset_origin = [ 0.0, 0.0, 0.0 ] offset_angles = [ 0.0, 0.0, 0.0 ] filename = "models/shared/%s_phys.fbx" import_scale = 1.0 faceMergeAngle = 10.0 maxHullVertices = 32 import_mode = "HullPerElement" optimization_algorithm = "QEM" %s },'%(sp,n,F)
    else: phys=''                                        # no col_ objects in Blender = walk-through in both games
    return HDR+'''{
 rootNode = { _class = "RootNode" children = [
  { _class = "MaterialGroupList" children = [ { _class = "DefaultMaterialGroup" remaps = [ %s ] use_global_default = false global_default_material = "" }, ] },
  { _class = "PhysicsShapeList" children = [ %s ] },
  { _class = "RenderMeshList" children = [ { _class = "RenderMeshFile" name = "%s" filename = "models/shared/%s.fbx" import_translation = [ 0.0, 0.0, 0.0 ] import_rotation = [ 0.0, 0.0, 0.0 ] import_scale = 1.0 align_origin_x_type = "None" align_origin_y_type = "None" align_origin_z_type = "None" parent_bone = "" %s }, ] },
 ] model_archetype = "%s" primary_associated_entity = "%s" anim_graph_name = "" base_model_name = "" }
}
'''%(rem,phys,n,n,F,*(("","prop_door_rotating") if n.startswith("door_leaf_") else ("static_prop_model","prop_static")))      # swinging door leaves: no archetype, like Valve's own door models
def tf_verts(mdl):
    d=open(mdl[:-4]+".vvd","rb").read(); lod0,=struct.unpack_from("<i",d,16); vs,=struct.unpack_from("<i",d,56); return [struct.unpack_from("<3f",d,vs+48*k+16) for k in range(lod0)]
def stats(V): return [[min(v[i] for v in V) for i in range(3)],[max(v[i] for v in V) for i in range(3)]]
TF2_ONLY=bool(os.environ.get("TF2_ONLY"))               # TF2_ONLY=1: rebuild only the TF2 models (the CS2 ones are left as they are)
ONLY=set(os.environ.get("ONLY_PROPS","").split())          # ONLY_PROPS="a b": build just those props
def build():
    ok=True; todo=[]
    for b in sorted(glob.glob(PROPS+"/*.blend")):
        if ONLY and os.path.basename(b)[:-6] not in ONLY: continue
        n=os.path.basename(b)[:-6]; o=f"{BUILD}/{n}"; r=subprocess.run([BLENDER,"-b",b,"-P",f"{ROOT}/tools/export_prop.py","--",o,n],capture_output=True,text=True,errors="replace")
        if "Traceback" in r.stdout+r.stderr: print(n,"EXPORT FAILED\n",(r.stdout+r.stderr)[-1500:]); ok=False; continue
        i=json.load(open(f"{o}/{n}.json")); meta=[json.load(open(f"{TEX}/{m}/texture.json")) if os.path.exists(f"{TEX}/{m}/texture.json") else {} for m in i["materials"]]
        miss=[m for m in i["materials"] if not os.path.isdir(f"{TEX}/{m}")]
        if miss: print(n,"uses materials with no shared texture:",miss); ok=False
        # ---- CS2 ----
        c=f"{CS_CONTENT}/models/shared"; os.makedirs(c,exist_ok=True)
        if not TF2_ONLY:
            for f in glob.glob(f"{o}/{n}*.fbx"): shutil.copy2(f,c)
            w(f"{c}/{n}.vmdl",vmdl(n,i,meta[-1].get("cs2_surfaceprop","default"))); todo.append((n,i))
        # ---- TF2 ----
        q=f'$modelname "shared/{n}.mdl"\n$staticprop\n$scale 1\n$origin 0 0 0 -90\n$surfaceprop "{meta[-1].get("tf2_surfaceprop","Default")}"\n$cdmaterials "models/shared/"\n$body body "{n}.smd"\n$sequence idle "{n}.smd" fps 1\n'
        if i["hulls"]: q+=f'$collisionmodel "{n}_phys.smd" {{\n\t$concave\n\t$maxconvexpieces 64\n\t$mass 100\n}}\n'
        w(f"{o}/{n}.qc",q); r=subprocess.run([STUDIOMDL,"-nop4","-game",f"{TF}/tf",f"{o}/{n}.qc".replace("/","\\")],capture_output=True,text=True,errors="replace",cwd=os.path.dirname(STUDIOMDL)); log=r.stdout+r.stderr
        src,dst=f"{TF}/tf/models/shared",f"{TF_CUSTOM}/models/shared"; os.makedirs(dst,exist_ok=True); got=glob.glob(f"{src}/{n}.*")
        for f in got: shutil.move(f,f"{dst}/{os.path.basename(f)}")
        if os.path.isdir(src) and not os.listdir(src): os.rmdir(src)
        e=[l for l in log.splitlines() if "ERROR" in l or "WARNING" in l]
        if not got: print(n,"TF2 FAILED",log[-1500:]); ok=False; continue
        V=tf_verts(f"{dst}/{n}.mdl"); s=stats(V); good=all(abs(s[a][k]-i[("min","max")[a]][k])<.1 for a in(0,1) for k in range(3)); ok&=good
        if i["hulls"]>1 and os.path.exists(f"{dst}/{n}.phy"):
            import phy; np_=len(phy.phy(f"{dst}/{n}.phy"))
            if np_<i["hulls"]: print(n,f"TF2 COLLISION WELDED: {np_} pieces instead of {i['hulls']} (pieces that touch or overlap become one lump)"); ok=False
        print(n,"TF2","size/facing match" if good else f"MISMATCH {s} vs {i['min']} {i['max']}","| files",sorted(os.path.splitext(f)[0][-4:]+os.path.splitext(f)[1] for f in got),"|",[l for l in log.splitlines() if "onvex" in l][:3],e[:5])
    import re
    if not todo: return ok
    rc,log=compile_cs2([f"{CS_CONTENT}/models/shared/{n}.vmdl" for n,_ in todo]); print("CS2 compile exit",rc,"|".join(log.strip().splitlines()[-1:]))
    if rc: print(log[-3000:]); ok=False
    for n,i in todo:
        p=f"{CS_GAME}/models/shared/{n}.vmdl_c"
        if not os.path.exists(p): print(n,"CS2 MISSING"); ok=False; continue
        t=subprocess.run([os.path.dirname(RC)+"/resourceinfo.exe","-i",p.replace("/","\\"),"-all"],capture_output=True,text=True,errors="replace",cwd=os.path.dirname(RC)).stdout
        vec=lambda k:[[float(x) for x in m.split(",")] for m in re.findall(k+r"\s*=\s*\[([^\]]+)\]",t)]
        e0=t.find("--- PHYS"); so=t[t.index("m_sceneObjects"):]; so=so[:so.find("m_Hull")] if "m_Hull" in so else so
        bb=[[[float(x) for x in m.split(",")] for m in re.findall(k+r"\s*=\s*\[([^\]]+)\]",so)] for k in("m_vMinBounds","m_vMaxBounds")]; lo=[min(q[j] for q in bb[0]) for j in range(3)]; hi=[max(q[j] for q in bb[1]) for j in range(3)]
        nh=len(re.findall(r"m_Hull\s*=",t)); good=all(abs(lo[j]-i["min"][j])<.1 and abs(hi[j]-i["max"][j])<.1 for j in range(3)); ok&=good and nh==i["hulls"]
        # collision centres must sit where Blender put them (catches 90/180 degree turns on symmetric props)
        C=vec("m_vCentroid"); want=i.get("hull_centres",[]); far=[w_ for w_ in want if min((sum((a-b)**2 for a,b in zip(w_,c))**.5 for c in C),default=99)>1.5]; ok&=not far
        print(n,"CS2","size/facing match" if good and not far else f"MISMATCH {lo} {hi} {far}","| collision pieces",nh,"of",i["hulls"],"|",sorted(set(re.findall(r"materials/shared/[\w]+\.vmat",t))))
    return ok
if __name__=="__main__": print("ALL OK" if build() else "PROBLEMS")
