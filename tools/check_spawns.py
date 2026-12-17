"""Does a TF2 standing hull (49x49x83) fit at every spawn, and is there floor beneath it?"""
import sys,re,numpy as np
from scipy.optimize import linprog
from srctools import VMF,Keyvalues
with open(sys.argv[1]) as f: vmf=VMF.parse(Keyvalues.parse(f))
B=[]
for s in list(vmf.brushes)+[s for e in vmf.entities if not e["classname"].startswith(("trigger_","func_respawn","func_regen")) for s in e.solids]:
    N,D=[],[]
    for f in s.sides:
        a,b,c=(np.array([p.x,p.y,p.z]) for p in f.planes); n=np.cross(a-b,c-b); n/=np.linalg.norm(n); N.append(n); D.append(n@b)
    B.append((np.array(N),np.array(D),s.id,s.sides[0].mat))
def hits(lo,hi,eps=.1):
    lo,hi=np.array(lo)+eps,np.array(hi)-eps; r=[]
    for N,D,i,m in B:
        if (np.where(N>0,lo,hi)*N).sum(1).max() and ((np.where(N>0,lo,hi)*N).sum(1)>=D).any(): continue
        if linprog([0,0,0],A_ub=N,b_ub=D,bounds=list(zip(lo,hi))).status==0: r.append((i,m))
    return r
bad=0
for e in vmf.entities:
    if e["classname"]!="info_player_teamspawn": continue
    x,y,z=map(float,e["origin"].split()); h=hits((x-24.5,y-24.5,z),(x+24.5,y+24.5,z+83)); fl=hits((x-24.5,y-24.5,z-24),(x+24.5,y+24.5,z))
    if h or not fl: bad+=1; print(e["TeamNum"],e["origin"],"BLOCKED by",h,"floor" if fl else "NO FLOOR")
print("bad spawns:",bad)
