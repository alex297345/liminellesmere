import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..")).replace("\\","/")
CS="E:/SteamLibrary/steamapps/common/Counter-Strike Global Offensive"; ADDON="the"
CS_CONTENT=f"{CS}/content/csgo_addons/{ADDON}"; CS_GAME=f"{CS}/game/csgo_addons/{ADDON}"; RC=f"{CS}/game/bin/win64/resourcecompiler.exe"
TF="F:/SteamLibrary/steamapps/common/Team Fortress 2"; TF_CUSTOM=f"{TF}/tf/custom/shared_map_assets"; STUDIOMDL=f"{TF}/bin/studiomdl.exe"
BLENDER="C:/Program Files/Blender Foundation/Blender 5.1/blender.exe"; TEX=f"{ROOT}/shared/textures"; PROPS=f"{ROOT}/shared/props"; BUILD=f"{ROOT}/build"
TF2_MODES={"koth":"King of the Hill","cp":"3 control points"}       # every TF2 mode of the school: <key>_school_aN, made by add_<key>.py (build.py), listed on the site (export_modes.py) and published (publish_release.py)
