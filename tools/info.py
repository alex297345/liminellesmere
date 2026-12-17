from walk import *
from srctools.bsp import BSP
vmf,B=brushes("../maps/tf2_the.vmf")
def box(n,a,b):
    print("--",n)
    for N,D,lo,hi,s in B:
        if (lo<b).all() and (hi>a).all(): print("  ",s.id,lo.round().tolist(),hi.round().tolist(),s.sides[0].mat[:24],s.visgroup_ids)
box("BLU yard",np.array([-2960,-2060,2]),np.array([-2240,-1120,400]))
box("RED room W/S walls",np.array([2500,-2660,34]),np.array([2680,-1490,170]))
box("RED room S wall",np.array([2680,-2660,34]),np.array([3440,-2630,170]))
box("mid",np.array([-500,-2660,2]),np.array([1400,-1810,400]))
b=BSP("F:/SteamLibrary/steamapps/common/Team Fortress 2/tf/maps/koth_viaduct.bsp")
for e in b.ents.entities:
    if e["classname"] in("func_regenerate","trigger_capture_area","func_respawnroom","func_respawnroomvisualizer"):
        m=b.bmodels[e]; print(e["classname"],e["origin"],e["TeamNum"],m.mins,m.maxes)
        if "visual" in e["classname"]: print({f.texinfo.mat for f in m.faces} if hasattr(m,"faces") else "")
    if "resupply" in e["model"]: print(e["origin"],e["angles"])
import struct
from srctools.vpk import VPK
v=VPK("F:/SteamLibrary/steamapps/common/Team Fortress 2/tf/tf2_misc_dir.vpk")
for m in("resupply_locker","cap_point_base"):
    d=v["models/props_gameplay/%s.mdl"%m].read(); print(m,"hull",struct.unpack_from("<6f",d,104))
print([f.filename for f in v if "no_entry" in f.filename.lower() and f.filename.endswith("vmt")])
lo,hi=(-3400,-5000,-16),(4200,700,304)
for half in(6,):
    g=Grid(B,lo,hi); import scipy.ndimage as nd
    S=nd.binary_dilation(g.S[:,:,:],structure=np.ones((7,7,1),bool))            # +24 => 96-wide hull
    g2=Grid.__new__(Grid); g2.lo,g2.n,g2.S=g.lo,g.n,S
    F=S.copy()
    for ax in(0,1):
        F=nd.maximum_filter1d(F.astype(np.uint8),7,axis=ax)>0
    cs=np.cumsum(np.pad(F,[(0,0),(0,0),(1,10)]).astype(np.int32),axis=2); up=(cs[:,:,10:10+g.n[2]]-cs[:,:,:g.n[2]])>0
    bl=np.zeros_like(F); bl[:,:,1:]=F[:,:,:-1]; bl[:,:,0]=True; g2.stand=~up&bl
    D=g2.dist([(192,-2200,8)]); 
    for n,p in(("RED",(3000,-2200,40)),("BLU",(-2650,-1600,8))): c=g2.near(p); print("96-wide route",n,c and D[c])
