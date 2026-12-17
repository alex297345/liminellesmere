import sys; from vmapgeo import *
els=load(sys.argv[1]); w=next(e for e in els if e.type=="CMapWorld"); sg=collections.Counter(); tools=collections.Counter()
for n,ps in walk(w):
    if n.type!="CMapMesh": continue
    v,fs=mesh(n)
    for l,m in fs:
        if "tools" in m: tools[(m,n["nodeID"])]+=1
    for c in components(fs):
        k,vol=classify(v,c); sg[(k,vol>0)]+=1
        u=v[sorted({i for l,_ in c for i in l})]; a,b=u.min(0),u.max(0)
        if (np.prod(b-a)>2e8 ) or (k!="open" and vol<0): print(n["nodeID"],k,round(vol),a.round(),b.round(),len(c),set(m for _,m in c))
print(sg); print(tools.most_common(20))
from srctools.vpk import VPK
names=[]
import glob
for p in glob.glob("F:/SteamLibrary/steamapps/common/Team Fortress 2/tf/tf2_misc_dir.vpk")+glob.glob("F:/SteamLibrary/steamapps/common/Team Fortress 2/hl2/hl2_misc_dir.vpk"):
    names+=[f.filename for f in VPK(p) if f.filename.endswith(".vmt")]
import re
for pat in ["nature/.*grass","nature/.*(dirt|gravel)","concrete/concretefloor","concrete/concretewall0","wood/wood_(wall|floor|beam)","wood/.*(plank|siding|floor)","brick/","carpet","metal/.*(corr|roof|ibeam)","(tile|ceiling)","plaster","building_template|shingle|roof","tools/tools(skybox|nodraw|playerclip|clip)\.","dev/(dev_measure(generic|wall)|reflect)","customdev"]:
    h=sorted({x[10:-4] for x in names if re.search("^materials/(?!models|vgui|effects|backpack|console|decals|overlays|signs|props|maps).*("+pat+")",x)}); print("##",pat,len(h),h[:38])
