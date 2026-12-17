"""python make_radar.py    CS2 minimap for the_school in the plain style of Valve's own radars, drawn straight from the map file (no render):
grounds and floors as flat grey tones (grass darkest, paving mid, indoor floors lightest), walls and solid buildings as plan lines, nothing outside,
A and B on the bomb sites. Writes panorama/images/overheadmaps/the_school_radar_psd.vtex (compiled) and resource/overviews/the_school.txt.
The radar cannot be turned: +x is right and +y is up, so the street is at the BOTTOM (the notes page shows it the other way up)."""
import math, os, re, sys; import numpy as np; from PIL import Image, ImageDraw, ImageFont; from vmapedit import *; from paths import *; from build_textures import compile_cs2
X0,X1,Y0,Y1=-3700,5700,-7700,5300; SIDE=Y1-Y0; PX=(X0+X1)/2-SIDE/2; PY=Y1; N=2048; SS=2; SCALE=SIDE/N      # per pixel of the picture as it is (2048): checked in game, with a 1024 scale everything was drawn twice too big
K=N*SS/SIDE; px=lambda x,y:((x-PX)*K,(PY-y)*K)
GRASS,HARD,FLOOR,BLOCK,WALL,EDGE=(52,60,54,236),(92,95,100,242),(140,143,150,248),(44,46,52,250),(18,19,22,255),(176,180,188,255)
def kind(ms):
    s=" ".join(ms); has=lambda *k:any(q in s for q in k)
    if has("carpet_","lino_","carpet03"): return FLOOR
    if has("deck","asphalt","paving","brick","concrete","sidewalk","cobble","stone_floor"): return HARD
    if has("planks","pwood","wood_ver3"): return FLOOR
    if has("grass","woodchip","dirt","gravel"): return GRASS
    return None
def hull(P):
    P=sorted(set(map(tuple,np.round(P,1)))); c=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    if len(P)<3: return P
    lo=[]; up=[]
    for p in P:
        while len(lo)>1 and c(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up)>1 and c(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
M=Map(f"{CS_CONTENT}/maps/the_school.vmap"); im=Image.new("RGBA",(N*SS,N*SS),(0,0,0,0)); d=ImageDraw.Draw(im); G=[]; B=[]; W=[]; ST=[]; LN=[]; CV=[]
DECK,STEP,STEPE,FURN,FURNE,BUSH,BUSHE,TREE,TREEE,GLASS,DOOR,FENCE,COVER,COVERE=(114,117,123,244),(122,125,131,248),(58,60,66,255),(176,179,186,255),(40,42,48,255),(70,88,70,255),(40,52,42,255),(64,92,66,150),(36,52,40,220),(126,178,208,255),(222,196,138,255),(128,132,138,255),(255,255,255,30),(214,218,226,130)
rect=lambda lo,hi:[px(lo[0],hi[1]),px(hi[0],lo[1])]
for i,e in M.ids.items():
    if e.type!="CMapMesh" or M.par[i].type=="CMapEntity": continue
    v=M.verts(e); lo,hi=v.min(0),v.max(0); s=hi-lo; ms=sorted({m.split("/")[-1][:-5] for m in e["meshData"]["materials"]}); mm=" ".join(ms); area=s[0]*s[1]
    if hi[2]<45 and area>2500:
        k=kind(ms)
        if k: G.append((hi[2],DECK if k==HARD and hi[2]>=20 else k,hull(v[:,:2])))
    elif hi[2]<9 and lo[2]>-6 and min(s[0],s[1])<=8 and max(s[0],s[1])>=40 and re.search(r"white_paint|plastic_|dark_metal",mm): LN.append((lo,hi,(204,184,96,255) if "yellow" in mm else (70,72,78,255) if "dark_metal" in mm else (206,208,212,255)))       # court and parking lines, joints
    elif 3<hi[2]<45 and 150<area<=2500 and kind(ms) in(HARD,FLOOR): ST.append((hi[2],lo,hi))                 # steps, landings, kerbs
    elif lo[2]>=100 and lo[2]<300 and s[2]<40 and area>4000 and re.search(r"corrugated",mm): CV.append((lo,hi))    # covered walkways and porch roofs
    elif lo[2]<70 and hi[2]>100 and not any("glass" in m for m in ms):
        if max(s[0],s[1])>2600 or lo[2]<-40: continue                # the shell round the whole map and the ground under it
        (W if min(s[0],s[1])<40 else B).append((lo,hi))
for z,k,P in sorted(G,key=lambda g:(g[1]==FLOOR,g[0])): d.polygon([px(*p) for p in P],fill=k) if len(P)>2 else None
for z,lo,hi in sorted(ST,key=lambda q:q[0]): d.rectangle(rect(lo,hi),fill=STEP,outline=STEPE,width=1)
for lo,hi,c_ in LN: a,b=rect(lo,hi); d.rectangle([a,(max(b[0],a[0]+1.5),max(b[1],a[1]+1.5))],fill=c_)
# ---- things standing on the ground: their real footprints from the model sizes ----
import json, glob
BB={k.split("/")[-1][:-5]:v for k,v in json.load(open("bounds.json")).items()}
for f in glob.glob(f"{BUILD}/*/*.json"):
    n=os.path.basename(f)[:-5]
    if os.path.basename(os.path.dirname(f))==n:
        try: j=json.load(open(f)); BB[n]=[j["min"],j["max"]]
        except Exception: pass
NO=re.compile(r"light|flourescent|clock|sign|curtain|computer|book|mug|food|cup|weed|rock_cluster|exit|glasswin|door_leaf|door_single|wall_bay|open_bay|glazed_screen|_frame|window|flag|sail|umbrella|railing|keyboard$|box_card|music_stand|dartboard")
PL=[]; FU=[]; TR=[]; WIN=[]; DR=[]; FN=[]
for e in M.ids.values():
    if e.type!="CMapEntity": continue
    p=e["entity_properties"]; n=str(p.get("model","")).split("/")[-1][:-5]; o=np.array(e["origin"],float); a=math.radians(e["angles"][1]); c_,s_=math.cos(a),math.sin(a); R=np.array([[c_,-s_],[s_,c_]])
    if not n: continue
    if "/glasswin/" in str(p.get("model","")):
        w=float(re.search(r"glasswin_(\d+)x",n)[1]); u=np.array([-s_,c_]); WIN.append((o[:2]-u*w/2,o[:2]+u*w/2)); continue
    if p.get("classname")=="prop_door_rotating" and n in BB:
        w=BB[n][1][1]; u=np.array([-s_,c_]); t=(-math.pi/2 if p.get("opendir")=="1" else math.pi/2) if p.get("tf2_state")=="open" else 0; u=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])@u; DR.append((o[:2],o[:2]+u*w)); continue
    if n.startswith("chainlink"):
        w=float((re.search(r"_(\d+)",n) or [0,100])[1]); u=np.array([-s_,c_]); FN.append((o[:2]-u*w/2,o[:2]+u*w/2)); continue
    if NO.search(n) or n not in BB or o[2]>100: continue
    lo,hi=(np.array(q,float)*np.array(e["scales"]) for q in BB[n]); 
    if hi[2]-lo[2]<10: continue
    if re.match(r"tree_|planter_tree",n): TR.append((o[:2],max(hi[0]-lo[0],hi[1]-lo[1])/2)); continue
    Q=[o[:2]+R@np.array(q) for q in((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))]
    (PL if re.search(r"shrub|bush|hedge|plant_|viburnum|barberry|groundcover|ivy|fern",n) else FU).append((Q,hi[2]-lo[2],n))
for Q,h,n in PL:                                                   # plants as soft round shapes, hedges as their true rectangles
    if "hedge" in n: d.polygon([px(*q) for q in Q],fill=BUSH,outline=BUSHE); continue
    c0=np.mean(Q,0); r=min(np.linalg.norm(Q[1]-Q[0]),np.linalg.norm(Q[2]-Q[1]))/2*1.1; d.ellipse([px(c0[0]-r,c0[1]+r),px(c0[0]+r,c0[1]-r)],fill=BUSH,outline=BUSHE)
for Q,h,n in FU:
    small=re.search(r"chair|stool|bin_small",n); d.polygon([px(*q) for q in Q],fill=(150,153,160,255) if small else FURN,outline=None if small else FURNE)
for lo,hi in B: d.rectangle(rect(lo,hi),fill=BLOCK,outline=EDGE,width=2*SS)
t=1.6*SS
for lo,hi in W: a,b=rect(lo,hi); d.rectangle([(a[0]-t/2,a[1]-t/2),(max(b[0],a[0])+t/2,max(b[1],a[1])+t/2)],fill=WALL)
for e in M.ids.values():                                           # wall sections that are models: a line as wide as the section, open where its doorway is
    if e.type!="CMapEntity": continue
    m=str(e["entity_properties"].get("model","")).split("/")[-1][:-5]
    if not re.match(r"(wall_bay|open_bay|glazed_screen)",m): continue
    w=float((re.search(r"(1\d\d)",m) or [0,151 if m.startswith("open_bay") and "166" not in m else 163])[1]); a=math.radians(e["angles"][1]); u=np.array([-math.sin(a),math.cos(a)]); o=np.array(e["origin"][:2])
    gap=118 if re.search(r"_door$|_foyer$|_porch$",m) else 64 if m.endswith("_single") else 0
    if m.endswith("_foyer"): w=304
    for s0,s1 in(((-w/2,-gap/2),(gap/2,w/2)) if gap else ((-w/2,w/2),)): d.line([px(*(o+u*s0)),px(*(o+u*s1))],fill=WALL,width=int(2.2*SS))
for a,b in FN: d.line([px(*a),px(*b)],fill=FENCE,width=SS)
for a,b in WIN: d.line([px(*a),px(*b)],fill=GLASS,width=int(1.6*SS))                # windows: pale blue in the wall line
for a,b in DR: d.line([px(*a),px(*b)],fill=DOOR,width=int(1.8*SS))                  # door leaves, as they stand at the start
ov=Image.new("RGBA",im.size,(0,0,0,0)); do=ImageDraw.Draw(ov)
for lo,hi in CV: do.rectangle(rect(lo,hi),fill=COVER,outline=COVERE,width=SS)
# trees are left off (the user's choice, 2026-12-17: they hid the ground, and Valve's radars leave foliage out)
for e in M.ids.values():                                           # bomb site zones
    if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="func_bomb_target":
        V_=np.vstack([M.verts(m) for m in e["children"]]); do.rectangle(rect(V_.min(0),V_.max(0)),fill=(255,150,40,46),outline=(255,176,64,230),width=2*SS)
im.alpha_composite(ov)
im=im.resize((N,N),Image.LANCZOS); d=ImageDraw.Draw(im)
try: F=ImageFont.truetype("arialbd.ttf",44)
except OSError: F=ImageFont.load_default()
for e in M.ids.values():                                           # bomb sites
    if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="func_bomb_target":
        c=np.mean([M.verts(m)[:,:2].mean(0) for m in e["children"]],0); x,y=px(*c); x,y=x/SS,y/SS; L="AB"[int(e["entity_properties"].get("bomb_site_designation") or 0)]
        d.text((x,y),L,font=F,fill=(255,176,64,255),anchor="mm",stroke_width=3,stroke_fill=(20,20,22,255))
out=f"{BUILD}/radar"; os.makedirs(out,exist_ok=True); im.save(out+"/radar.png"); bg=Image.new("RGBA",im.size,(12,13,16,255)); bg.alpha_composite(im); bg.convert("RGB").resize((1024,1024)).save(out+"/radar_preview.jpg",quality=90)
dd=f"{CS_CONTENT}/panorama/images/overheadmaps"; os.makedirs(dd,exist_ok=True); im.save(dd+"/the_school_radar.png"); vt=dd+"/the_school_radar_psd.vtex"
# the game asks for <map>_radar_psd.vtex_c. The compiler will not take a .psd or .png by itself ("Failed to find compiler"), so a .vtex text file names the picture
open(vt,"w",newline="\n").write('''<!-- dmx encoding keyvalues2_noids 1 format vtex 1 -->
"CDmeVtex"
{
	"m_inputTextureArray" "element_array"
	[
		"CDmeInputTexture"
		{
			"m_name" "string" "0"
			"m_fileName" "string" "panorama/images/overheadmaps/the_school_radar.png"
			"m_colorSpace" "string" "srgb"
			"m_typeString" "string" "2D"
		}
	]
	"m_outputTypeString" "string" "2D"
	"m_outputFormat" "string" "BGRA8888"
	"m_textureOutputChannelArray" "element_array"
	[
		"CDmeTextureOutputChannel"
		{
			"m_inputTextureArray" "string_array" [ "0" ]
			"m_srcChannels" "string" "rgba"
			"m_dstChannels" "string" "rgba"
			"m_mipAlgorithm" "CDmeImageProcessor"
			{
				"m_algorithm" "string" "None"
				"m_stringArg" "string" ""
				"m_vFloat4Arg" "vector4" "0 0 0 0"
			}
			"m_outputColorSpace" "string" "srgb"
		}
	]
}
''')
for g in(CS_GAME,CS_CONTENT):
    os.makedirs(g+"/resource/overviews",exist_ok=True)
    open(g+"/resource/overviews/the_school.txt","w",newline="\n").write(f'''// made by tools/make_radar.py
"the_school"
{{
	"material"	"overviews/the_school"
	"pos_x"		"{PX:.0f}"	// upper left world coordinate
	"pos_y"		"{PY:.0f}"
	"scale"		"{SCALE:.4f}"
}}
''')
if "--nocompile" not in sys.argv: c,o=compile_cs2([vt]); print("radar compile exit",c,"|",[l for l in o.splitlines() if "OK:" in l or "rror" in l][-2:])
print(f"pos_x {PX:.0f} pos_y {PY:.0f} scale {SCALE:.4f} | grounds {len(G)} steps {len(ST)} lines {len(LN)} covers {len(CV)} blocks {len(B)} walls {len(W)} | furniture {len(FU)} plants {len(PL)} trees {len(TR)} windows {len(WIN)} doors {len(DR)} fences {len(FN)}")
