"""python tf2_glass_sides.py <koth vmf without .vmf>   (build.py runs it before compiling)
A pane of breakable glass stays breakable only if TF2 players can stand on both sides of it; glass into a shut room becomes plain glass (func_detail),
so classrooms stay closed in TF2 (docs/2026-12-15-glass-and-doors-design.md)."""
import sys, numpy as np, walk_tf2 as W
base=sys.argv[1]; vmf,B,P,_=W.load(base); lo,hi=(-5600,-7700,-16),(5700,3000,240)
G0=W.Fine(B,lo,hi); G=W.Fine(P,lo,hi,G0)
sp=[[float(x) for x in e["origin"].split()] for e in vmf.entities if e["classname"]=="info_player_teamspawn"]; R,_=G.flood(sp)
def reach(x,y,z0,z1):
    i,j=int((x-lo[0])/4),int((y-lo[1])/4)
    if not(0<=i<R.shape[0] and 0<=j<R.shape[1]): return False
    k0,k1=max(int((z0-lo[2])/8),0),min(int((z1-lo[2])/8)+1,R.shape[2])
    return R[max(i-2,0):i+3,max(j-2,0):j+3,k0:k1].any()
keep=plain=0
for e in vmf.entities:
    if e["school_glass"]!="1": continue
    a,b=None,None
    for s in e.solids:
        l,h=s.get_bbox(); l=np.array([l.x,l.y,l.z]); h=np.array([h.x,h.y,h.z]); a=l if a is None else np.minimum(a,l); b=h if b is None else np.maximum(b,h)
    c=(a+b)/2; k=int(np.argmin((b-a)[:2])); n=np.eye(3)[k]
    both=all(reach(*(c+s*n*34)[:2],a[2]-130,b[2]-20) for s in(-1,1))
    if both: keep+=1; continue
    plain+=1; e["classname"]="func_detail"
    for key in("material","health","propdata","spawnflags","minhealthdmg","explodemagnitude","nodamageforces","PerformanceMode","disableshadows","origin"): del e[key]
with open(base+".vmf","w") as f: vmf.export(f)
print("glass: breakable",keep,"| plain (into a shut room or out of reach)",plain)
