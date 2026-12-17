from walk import *; import scipy.ndimage as nd, sys
vmf,B=brushes(sys.argv[1]); g=Grid(B,(-3400,-5000,-16),(4200,700,304)); P=(200,-2200,2)
cp=next(e for e in vmf.entities if e["classname"]=="team_control_point"); P=tuple(map(float,cp["origin"].split())); D=g.dist([P])
for n,s in(("RED",(3000,-2210,34)),("BLU",(-2675,-1590,2))):
    c=g.near(s); path=[c]
    while D[c]>0:
        b=None
        for a in(-1,0,1):
            for q in(-1,0,1):
                x,y=c[0]+a,c[1]+q
                if (a or q) and 0<=x<g.n[0] and 0<=y<g.n[1]:
                    for z in np.flatnonzero(np.isfinite(D[x,y])):
                        if -30<=z-c[2]<=30 and (b is None or D[x,y,z]<D[b]): b=(x,y,int(z))
        if b is None or D[b]>=D[c]: break
        c=b; path.append(c)
    print(n,"steps",len(path)); last=None; out=[]
    for c in path:
        sl=g.S[:,:,c[2]+3:c[2]+9]; R=14; i0,j0=max(c[0]-R,0),max(c[1]-R,0); w=sl[i0:c[0]+R+1,j0:c[1]+R+1].any(2); I=np.argwhere(w)
        # corridor width = free run across, smallest of x / y axis
        def run(ax):
            k=0
            for sgn in(1,-1):
                for t in range(1,R+1):
                    p=[c[0],c[1]]; p[ax]+=sgn*t
                    if p[ax]<0 or p[ax]>=g.n[ax] or sl[p[0],p[1]].any(): break
                    k+=1
            return (k+1)*8
        wd=min(run(0),run(1)); pos=(np.array(c)*8+g.lo).round().tolist(); head=g.S[c[0],c[1],c[2]:]; hh=int(np.argmax(head))*8 if head.any() else 999
        out.append((wd,hh,pos))
    prev=None
    for wd,hh,pos in out:
        if wd<104 or hh<96:
            if prev is None or np.hypot(pos[0]-prev[0],pos[1]-prev[1])>60: print("   tight ~%d wide, %d high at"%(wd,hh),pos)
            prev=pos
    print("   via",[o[2] for o in out[::40]])
