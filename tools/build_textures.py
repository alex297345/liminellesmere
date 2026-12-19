"""shared/textures/<name>/{color,normal,rough,ao}.png -> CS2 .vmat (compiled) and TF2 .vtf/.vmt"""
import json, os, re, shutil, subprocess; from PIL import Image, ImageOps; from srctools.vtf import VTF, ImageFormats, VTFFlags; from paths import *; import look
def pot(im,cap=1024):
    f=lambda v:min(cap,2**round(__import__("math").log2(v))); return im.resize((f(im.width),f(im.height)),Image.LANCZOS)
def vtf(im,out,normal=False,alpha=None):
    im=pot(im).convert("RGBA"); im.putalpha(pot(alpha).convert("L")) if alpha else 0; v=VTF(im.width,im.height,version=(7,4),fmt=ImageFormats.DXT5 if normal or alpha else ImageFormats.DXT1,thumb_fmt=ImageFormats.DXT1,flags=VTFFlags.NORMAL if normal else VTFFlags.EMPTY)
    v.get().copy_from(im.tobytes()); v.compute_mipmaps(); os.makedirs(os.path.dirname(out),exist_ok=True)
    with open(out,"wb") as f: v.save(f)
def w(p,s):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w",newline="\n").write(s)
def compile_cs2(files):
    rc,out=0,""                                # in batches: with 120 textures one command line became too long for Windows (2026-12-19)
    for k in range(0,len(files),60): r=subprocess.run([RC,"-nop4","-fshallow",*sum((["-i",f.replace("/","\\")] for f in files[k:k+60]),[])],capture_output=True,text=True,errors="replace",cwd=os.path.dirname(RC)); rc=rc or r.returncode; out+=r.stdout+r.stderr
    return rc,out
def build():
    vm=[]
    for n in sorted(os.listdir(TEX)):
        d=f"{TEX}/{n}"
        if not os.path.exists(d+"/color.png") or look.LOOK and n.startswith("scan_"): continue      # scan_*: sources for look.py, not materials
        d=look.resolve(n,d)
        m=json.load(open(d+"/texture.json")) if os.path.exists(d+"/texture.json") else {}; has=lambda k:os.path.exists(f"{d}/{k}.png")
        # ---- CS2 ----
        c=f"{CS_CONTENT}/materials/shared"; os.makedirs(c,exist_ok=True)
        for k in("color","normal","rough","ao","alpha"):
            if has(k): shutil.copy2(f"{d}/{k}.png",f"{c}/{n}_{k}.png")
        t=lambda k,dflt:f"materials/shared/{n}_{k}.png" if has(k) else f"materials/default/default_{dflt}.tga"; met="[1.000 1.000 1.000 0.000]" if m.get("metal") else "materials/default/default_metal.tga"; sp=m.get("cs2_surfaceprop","default")
        w(f"{c}/{n}.vmat",f'''// built by tools/build.py from shared/textures/{n}
Layer0
{{
	shader "csgo_environment.vfx"
	TextureAmbientOcclusion1 "{t('ao','ao')}"
	TextureColor1 "{t('color','color')}"
	TextureHeight1 "materials/default/default_height.tga"
	TextureMetalness1 "{met}"
	TextureNormal1 "{t('normal','normal')}"
	TextureRoughness1 "{t('rough','rough')}"
	TextureTintMask1 "materials/default/default_mask.tga"
	SystemAttributes
	{{
		PhysicsSurfaceProperties "{sp}"
	}}
}}
''')
        if m.get("opacity"):
            tr=Image.new("L",(64,64),int(255*m["opacity"])); tr.save(f"{c}/{n}_trans.png")
            clear=f'''// built by tools/build.py from shared/textures/{n}
Layer0
{{
	shader "csgo_complex.vfx"
	F_TRANSLUCENT 1
	g_flMetalness "0.000"
	TextureAmbientOcclusion "{t('ao','ao')}"
	TextureColor "{t('color','color')}"
	TextureTranslucency "materials/shared/{n}_trans.png"
	TextureNormal "{t('normal','normal')}"
	TextureRoughness "{t('rough','rough')}"
	SystemAttributes
	{{
		PhysicsSurfaceProperties "{sp}"
	}}
}}
'''; w(f"{c}/{n}.vmat",clear)
        if 0 and look.LOOK and has("alpha") and re.match(r"(sprig_|leaf_|flower_)",n):       # SWITCHED OFF 2026-12-20: in the game every leaf flickers instead of swaying (user). The shader's animation needs per-vertex data our tree models do not have; two stills differing is NOT proof of a sway
            # leaves that move: Valve's foliage shader with its simple vertex animation (docs/photoreal_todo.md item 11). CS2 only
            w(f"{c}/{n}_prop.vmat",f'''// built by tools/build.py from shared/textures/{n}
Layer0
{{
	shader "csgo_foliage.vfx"
	F_ALPHA_TEST 1
	F_RENDER_BACKFACES 1
	F_VERTEX_ANIMATION 1
	TextureAmbientOcclusion "{t('ao','ao')}"
	TextureColor "{t('color','color')}"
	TextureTranslucency "{t('alpha','trans')}"
	TextureNormal "{t('normal','normal')}"
	TextureRoughness "{t('rough','rough')}"
	SystemAttributes
	{{
		PhysicsSurfaceProperties "{sp}"
	}}
}}
''')
        else: w(f"{c}/{n}_prop.vmat",clear if m.get("opacity") else f'''// built by tools/build.py from shared/textures/{n}
Layer0
{{
	shader "csgo_complex.vfx"
	{'F_ALPHA_TEST 1' if has('alpha') else ''}
	{'F_RENDER_BACKFACES 1' if has('alpha') and not m.get('onesided') else ''}
	g_flMetalness "{'1.000' if m.get('metal') else '0.000'}"
	TextureAmbientOcclusion "{t('ao','ao')}"
	TextureColor "{t('color','color')}"
	{'TextureTranslucency "'+t('alpha','trans')+'"' if has('alpha') else ''}
	TextureNormal "{t('normal','normal')}"
	TextureRoughness "{t('rough','rough')}"
	SystemAttributes
	{{
		PhysicsSurfaceProperties "{sp}"
	}}
}}
''')
        if m.get("overlay"):
            # dirt and wear that lies on another surface (make_decal_textures.py): texture.json "overlay": true, or a number = another blend mode
            # csgo_static_overlay.vfx, F_BLEND_MODE: 0 opaque, 1 translucent, 2 alpha test, 3 mod2x, 4 additive, 5 multiply (read from the game's shader files). The see-through part must be its own picture
            # (TextureTranslucency): an alpha channel inside the colour picture is ignored and the overlay comes out as a solid rectangle (first trial build, 2026-12-19)
            ov=m["overlay"]
            w(f"{c}/{n}.vmat",f'''// built by tools/build.py from shared/textures/{n}
Layer0
{{
	shader "csgo_static_overlay.vfx"
	F_BLEND_MODE {1 if ov is True else int(ov)}
	TextureColor "materials/shared/{n}_color.png"
	TextureTranslucency "materials/shared/{n}_alpha.png"
	TextureNormal "materials/default/default_normal.tga"
	TextureRoughness "materials/shared/{n}_rough.png"
	g_flModelTintAmount "1.000"
	g_bFogEnabled "1"
}}
''')
        vm+=[f"{c}/{n}.vmat",f"{c}/{n}_prop.vmat"]
        # ---- TF2 ----
        o=f"{TF_CUSTOM}/materials/shared/{n}"; vtf(Image.open(d+"/color.png"),o+".vtf",alpha=Image.open(d+"/alpha.png") if has("alpha") else Image.new("L",Image.open(d+"/color.png").size,int(255*m["opacity"])) if m.get("opacity") else None); bump="\t\"$alphatest\" \"1\"\n\t\"$alphatestreference\" \".5\"\n"+("" if m.get("onesided") else "\t\"$nocull\" \"1\"\n") if has("alpha") else ""
        if m.get("opacity"): bump='\t"$translucent" "1"\n\t"$nocull" "1"\n'
        elif has("normal"):
            r,g,b=Image.open(d+"/normal.png").convert("RGB").split(); vtf(Image.merge("RGB",(r,ImageOps.invert(g),b)),o+"_normal.vtf",True); bump+=f'\t"$bumpmap" "shared/{n}_normal"\n'   # Source 1 wants Y-
        s=m.get("tf2_surfaceprop","Default"); glow=m.get("glow"); gl=""
        if glow: im=Image.open(d+"/color.png").convert("RGB"); bump=""; vtf(im,f"{TF_CUSTOM}/materials/models/shared/{n}_glow.vtf",alpha=Image.new("L",im.size,int(255*glow))); gl='\t"$selfillum" "1"\n'
        w(o+".vmt",f'"LightmappedGeneric"\n{{\n\t"$basetexture" "shared/{n}"\n{bump}\t"$surfaceprop" "{s}"\n}}\n')
        import re
        if not re.match(r"(sprig_|leaf_|flower_)",n): bump=re.sub(r'\t"\$bumpmap"[^\n]*\n',"",bump)      # with a bump map TF2 ignores the light baked into a model and lights all of it from ONE point: dull or black walls (found 2026-12-17). Leaves are lit that way on purpose
        w(f"{TF_CUSTOM}/materials/models/shared/{n}.vmt",f'"VertexLitGeneric"\n{{\n\t"$basetexture" "{"models/shared/"+n+"_glow" if glow else "shared/"+n}"\n{bump}{gl}\t"$surfaceprop" "{s}"\n}}\n'); print("texture",n)
    sky=f"{BUILD}/ph/raw/sky_trial.exr"       # the photographed sky of the look trial (fetch_scanned.py downloads it, scratch_saved/skyprep.py dims the sun's disc); CS2 only
    if os.path.exists(sky):
        shutil.copy2(sky,f"{c}/sky_trial.exr"); w(f"{c}/sky_trial.vmat",'''// built by tools/build_textures.py: Poly Haven kloofendal_38d_partly_cloudy_puresky (CC0), sun disc clamped
Layer0
{
	shader "sky.vfx"
	SkyTexture "materials/shared/sky_trial.exr"
	g_flBrightnessExposureBias "0.000"
	g_flRenderOnlyExposureBias "-0.600"
}
'''); vm.append(f"{c}/sky_trial.vmat")
    sk=f"{BUILD}/ph/tf2sky"                   # the same sky for TF2: six faces cut by scratch_saved/sky_tf2.py -> materials/skybox/school_sky??; vmap2vmf.py names it, build.py packs it
    if look.LOOK and os.path.exists(sk+"/up.png"):
        for f in("rt","bk","lf","ft","up","dn"):
            im=Image.open(f"{sk}/{f}.png").convert("RGBA"); v=VTF(im.width,im.height,version=(7,4),fmt=ImageFormats.DXT1,thumb_fmt=ImageFormats.DXT1,flags=VTFFlags.CLAMP_S|VTFFlags.CLAMP_T); v.get().copy_from(im.tobytes()); v.compute_mipmaps()
            o=f"{TF_CUSTOM}/materials/skybox/school_sky{f}"; os.makedirs(os.path.dirname(o),exist_ok=True)
            with open(o+".vtf","wb") as fh: v.save(fh)
            w(o+".vmt",f'"UnlitGeneric"\n{{\n\t"$basetexture" "skybox/school_sky{f}"\n\t"$nofog" "1"\n\t"$ignorez" "1"\n}}\n')
        print("TF2 sky school_sky written")
    rc,log=compile_cs2(vm); bad=[l for l in log.splitlines() if any(k in l.lower() for k in("error","fail","warn"))]; print("CS2 compile exit",rc); print("\n".join(bad[-25:] if rc or bad else log.splitlines()[-4:]))
    for f in vm:
        g=f.replace("/content/","/game/")+"_c"; print("  ","ok " if os.path.exists(g) and os.path.getmtime(g)>=os.path.getmtime(f)-2 else "MISSING",g[-40:])
if __name__=="__main__": build()
